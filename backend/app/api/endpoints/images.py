from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Response
from sqlalchemy.orm import Session
from typing import List
import shutil
import uuid
import cv2
from pathlib import Path

from app.db.session import get_db
from app.crud.crud_image import crud_image
from app.crud.crud_project import crud_project
from app.schemas.image import ImageResponse, ImageCreate
from app.api.deps import get_current_user
from app.core.config import settings
from app.models.user import User
from app.services.cv_service import ComputerVisionService

router = APIRouter()

@router.post("/upload", response_model=ImageResponse)
def upload_image(
    project_id: int = Form(...),
    modality: str = Form(...), # MRI, CT, PET, X-Ray, Microscopy
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Saves an uploaded biomedical file, validates integrity, extracts headers, and registers details.
    """
    # Verify project exists and is owned by user
    project = crud_project.get(db, id=project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Unauthorized project access")

    # Generate unique storage name to avoid collisions
    file_uuid = uuid.uuid4().hex
    file_ext = Path(file.filename).suffix
    saved_filename = f"{file_uuid}{file_ext}"
    temp_dest = settings.UPLOAD_DIR / saved_filename

    # Stream upload directly to disk
    try:
        with temp_dest.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to write image file: {str(e)}")

    # Validate image integrity
    is_valid, err_msg, dims = ComputerVisionService.validate_image(str(temp_dest))
    if not is_valid:
        temp_dest.unlink() # Cleanup invalid file
        raise HTTPException(status_code=400, detail=f"Invalid image file: {err_msg}")

    # Extract metadata
    metadata = ComputerVisionService.extract_metadata(str(temp_dest))
    
    # Save image database record
    image_in = ImageCreate(
        filename=saved_filename,
        original_filename=file.filename,
        filepath=str(temp_dest),
        format=file_ext.replace(".", "").upper(),
        modality=modality,
        width=dims[0] if dims else None,
        height=dims[1] if dims else None,
        metadata_json=metadata,
        project_id=project_id,
        uploaded_by_id=current_user.id
    )
    
    return crud_image.create(db, obj_in=image_in)

@router.get("/project/{project_id}", response_model=List[ImageResponse])
def read_project_images(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Lists all image records indexed under a project.
    """
    project = crud_project.get(db, id=project_id)
    if not project or project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    return crud_image.get_multi_by_project(db, project_id=project_id)

@router.get("/{image_id}", response_model=ImageResponse)
def read_image_details(
    image_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Retrieves full image record by index.
    """
    img = crud_image.get(db, id=image_id)
    if not img:
        raise HTTPException(status_code=404, detail="Image record not found")
    # Verify owner project
    project = crud_project.get(db, id=img.project_id)
    if project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    return img

@router.get("/{image_id}/stream")
def stream_image_as_png(
    image_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Renders medical DICOM and NIfTI arrays or normal images on-the-fly to PNG,
    enabling direct browser visual representation.
    """
    img = crud_image.get(db, id=image_id)
    if not img:
        raise HTTPException(status_code=404, detail="Image record not found")
        
    project = crud_project.get(db, id=img.project_id)
    if project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    try:
        # Load any modality into a unified grayscale numpy matrix
        np_arr = ComputerVisionService.load_image_to_numpy(img.filepath)
        
        # Encode array to standard PNG bytes
        _, encoded_png = cv2.imencode(".png", np_arr)
        return Response(content=encoded_png.tobytes(), media_type="image/png")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image conversion failed: {str(e)}")
