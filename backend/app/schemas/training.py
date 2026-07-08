from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from datetime import datetime

class TrainingSessionBase(BaseModel):
    dataset_name: str
    architecture: str
    epochs: Optional[int] = 10

class TrainingSessionCreate(TrainingSessionBase):
    pass

class TrainingSessionResponse(BaseModel):
    id: int
    dataset_name: str
    architecture: str
    epochs: int
    status: str
    metrics_log: List[Dict[str, Any]]
    confusion_matrix: Dict[str, Any]
    roc_curve: Dict[str, Any]
    precision_recall_curve: Dict[str, Any]
    model_filepath: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
