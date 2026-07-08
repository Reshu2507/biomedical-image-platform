from typing import Optional, Any, Dict
from pydantic import BaseModel
from datetime import datetime

class ImageBase(BaseModel):
    filename: str
    original_filename: str
    modality: str
    format: str

class ImageCreate(ImageBase):
    filepath: str
    project_id: int
    uploaded_by_id: int
    width: Optional[int] = None
    height: Optional[int] = None
    metadata_json: Optional[Dict[str, Any]] = {}

class ImageResponse(BaseModel):
    id: int
    filename: str
    original_filename: str
    format: str
    modality: str
    width: Optional[int] = None
    height: Optional[int] = None
    metadata_json: Dict[str, Any]
    project_id: int
    uploaded_by_id: int
    created_at: datetime

    class Config:
        from_attributes = True
