from typing import Optional, Dict, Any, List
from pydantic import BaseModel
from datetime import datetime

class AnalysisResultBase(BaseModel):
    image_id: int

class AnalysisResultCreate(AnalysisResultBase):
    status: Optional[str] = "pending"

class AnalysisResultUpdate(BaseModel):
    status: Optional[str] = None
    preprocessed_filepath: Optional[str] = None
    segmentation_filepath: Optional[str] = None
    explainability_filepath: Optional[str] = None
    classifications_json: Optional[Dict[str, Any]] = None
    detections_json: Optional[List[Any]] = None
    metrics_json: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None

class AnalysisResultResponse(BaseModel):
    id: int
    image_id: int
    status: str
    preprocessed_filepath: Optional[str] = None
    segmentation_filepath: Optional[str] = None
    explainability_filepath: Optional[str] = None
    classifications_json: Dict[str, Any]
    detections_json: List[Any]
    metrics_json: Dict[str, Any]
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class PipelineExecuteRequest(BaseModel):
    preprocess_methods: List[str] = ["clahe", "denoise"]
    segment_method: str = "watershed" # watershed, threshold, deep_unet
    classify_model: Optional[str] = "resnet18" # resnet18, vit
    detect_objects: Optional[bool] = True
    generate_explainability: Optional[bool] = True
