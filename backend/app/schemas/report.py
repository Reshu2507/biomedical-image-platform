from pydantic import BaseModel
from datetime import datetime

class ReportBase(BaseModel):
    name: str
    type: str # PDF, CSV

class ReportCreate(ReportBase):
    project_id: int
    generated_by_id: int
    filepath: str

class ReportResponse(BaseModel):
    id: int
    name: str
    type: str
    filepath: str
    project_id: int
    generated_by_id: int
    created_at: datetime

    class Config:
        from_attributes = True
