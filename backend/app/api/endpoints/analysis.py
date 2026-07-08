from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
import cv2
import numpy as np
from pathlib import Path

from app.db.session import get_db
from app.crud.crud_image import crud_image
from app.crud.crud_analysis import crud_analysis
from app.crud.crud_project import crud_project
from app.schemas.analysis import AnalysisResultResponse, PipelineExecuteRequest, AnalysisResultCreate, AnalysisResultUpdate
from app.api.deps import get_current_user
from app.core.config import settings
from app.models.user import User
from app.services.cv_service import ComputerVisionService
from app.services.segmentation_service import SegmentationService
from app.services.feature_extractor import FeatureExtractor
from app.services.classification_service import ClassificationService
from app.services.detection_service import DetectionService
from app.services.explainability_service import ExplainabilityService
from app.services.quantitative_service import QuantitativeService

router = APIRouter()

@router.post("/{image_id}/analyze", response_model=AnalysisResultResponse)
def execute_pipeline(
    image_id: int,
    request: PipelineExecuteRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Executes the multi-stage computer vision and deep learning pipeline.
    Applies filters, performs segmentation, classifies pathologies, localizes anomalies,
    extracts structural features, and generates explainability overlays.
    """
    # 1. Fetch image and authorize
    image = crud_image.get(db, id=image_id)
    if not image:
        raise HTTPException(status_code=404, detail="Image record not found")
    project = crud_project.get(db, id=image.project_id)
    if project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Unauthorized access to image data")

    # 2. Check if analysis result record already exists, or create a pending placeholder
    analysis = crud_analysis.get_by_image(db, image_id=image_id)
    if not analysis:
        analysis_in = AnalysisResultCreate(image_id=image_id, status="processing")
        analysis = crud_analysis.create(db, obj_in=analysis_in)
    else:
        analysis = crud_analysis.update(db, db_obj=analysis, obj_in=AnalysisResultUpdate(status="processing"))

    try:
        # Load raw matrix
        raw_arr = ComputerVisionService.load_image_to_numpy(image.filepath)
        
        # 3. Preprocessing stage
        preprocessed_arr = ComputerVisionService.preprocess_image(raw_arr, request.preprocess_methods)
        preprocessed_filename = f"prep_{image.filename.split('.')[0]}.png"
        preprocessed_path = settings.PREPROCESSED_DIR / preprocessed_filename
        cv2.imwrite(str(preprocessed_path), preprocessed_arr)

        # 4. Segmentation stage
        seg_method = request.segment_method.lower()
        if seg_method == "threshold":
            mask = SegmentationService.segment_threshold(preprocessed_arr)
        elif seg_method == "watershed":
            mask = SegmentationService.segment_watershed(preprocessed_arr)
        elif seg_method == "region_growing":
            mask = SegmentationService.segment_region_growing(preprocessed_arr)
        elif seg_method == "deep_unet":
            mask = SegmentationService.segment_deep_learning(preprocessed_arr)
        else:
            mask = SegmentationService.segment_threshold(preprocessed_arr) # Fallback

        seg_filename = f"seg_{image.filename.split('.')[0]}.png"
        seg_path = settings.SEGMENTED_DIR / seg_filename
        cv2.imwrite(str(seg_path), mask)

        # 5. Diagnostic Classification stage
        predicted_class, prob_dict = ClassificationService.classify_image(
            preprocessed_arr, architecture=request.classify_model
        )

        # 6. Localization/Detection stage
        detections = []
        if request.detect_objects:
            detections = DetectionService.detect_anomalies(preprocessed_arr, mask)

        # 7. Explainability map generation
        explain_path_str = None
        if request.generate_explainability:
            explain_filename = f"exp_{image.filename.split('.')[0]}.png"
            explain_path_str = ExplainabilityService.save_explainability_map(
                preprocessed_arr, mask, explain_filename
            )

        # 8. Quantitative Structural Extraction stage
        # Merge physical DICOM parameters if present
        metrics = QuantitativeService.compute_metrics(preprocessed_arr, mask, image.metadata_json)
        
        # Extract LBP and GLCM statistical textures
        texture_features = FeatureExtractor.extract_features(preprocessed_arr, mask)
        metrics["texture_descriptors"] = texture_features

        # 9. Update Database with complete diagnostic benchmarks
        analysis_update = AnalysisResultUpdate(
            status="completed",
            preprocessed_filepath=str(preprocessed_path),
            segmentation_filepath=str(seg_path),
            explainability_filepath=explain_path_str,
            classifications_json=prob_dict,
            detections_json=detections,
            metrics_json=metrics,
            error_message=None
        )
        analysis = crud_analysis.update(db, db_obj=analysis, obj_in=analysis_update)
        return analysis

    except Exception as e:
        crud_analysis.update(db, db_obj=analysis, obj_in=AnalysisResultUpdate(
            status="failed",
            error_message=str(e)
        ))
        raise HTTPException(status_code=500, detail=f"Diagnostic pipeline execution failed: {str(e)}")

@router.get("/{image_id}/result", response_model=AnalysisResultResponse)
def read_analysis_result(
    image_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Fetches the completed diagnostic analysis record for the image.
    """
    image = crud_image.get(db, id=image_id)
    if not image:
        raise HTTPException(status_code=404, detail="Image record not found")
    project = crud_project.get(db, id=image.project_id)
    if project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    analysis = crud_analysis.get_by_image(db, image_id=image_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis findings not generated for this image yet.")
    return analysis

@router.get("/{image_id}/preprocessed")
def stream_preprocessed_file(
    image_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Streams the preprocessed output file.
    """
    analysis = crud_analysis.get_by_image(db, image_id=image_id)
    if not analysis or not analysis.preprocessed_filepath:
        raise HTTPException(status_code=404, detail="Processed file not found")
    
    path = Path(analysis.preprocessed_filepath)
    if not path.exists():
        raise HTTPException(status_code=404, detail="File missing on storage server")
    
    img = cv2.imread(str(path))
    _, encoded = cv2.imencode(".png", img)
    return Response(content=encoded.tobytes(), media_type="image/png")

@router.get("/{image_id}/segmented")
def stream_segmented_file(
    image_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Streams the binary segmentation mask file.
    """
    analysis = crud_analysis.get_by_image(db, image_id=image_id)
    if not analysis or not analysis.segmentation_filepath:
        raise HTTPException(status_code=404, detail="Mask file not found")
    
    path = Path(analysis.segmentation_filepath)
    if not path.exists():
        raise HTTPException(status_code=404, detail="File missing on storage server")
    
    img = cv2.imread(str(path))
    _, encoded = cv2.imencode(".png", img)
    return Response(content=encoded.tobytes(), media_type="image/png")

@router.get("/{image_id}/explainability")
def stream_explainability_file(
    image_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Streams the diagnostic activation heatmap overlay file.
    """
    analysis = crud_analysis.get_by_image(db, image_id=image_id)
    if not analysis or not analysis.explainability_filepath:
        raise HTTPException(status_code=404, detail="Heatmap file not found")
    
    path = Path(analysis.explainability_filepath)
    if not path.exists():
        raise HTTPException(status_code=404, detail="File missing on storage server")
    
    img = cv2.imread(str(path))
    _, encoded = cv2.imencode(".png", img)
    return Response(content=encoded.tobytes(), media_type="image/png")
