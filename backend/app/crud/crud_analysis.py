from typing import Optional
from sqlalchemy.orm import Session
from app.models.analysis import AnalysisResult
from app.schemas.analysis import AnalysisResultCreate, AnalysisResultUpdate

class CRUDAnalysisResult:
    def get(self, db: Session, id: int) -> Optional[AnalysisResult]:
        return db.query(AnalysisResult).filter(AnalysisResult.id == id).first()

    def get_by_image(self, db: Session, *, image_id: int) -> Optional[AnalysisResult]:
        return db.query(AnalysisResult).filter(AnalysisResult.image_id == image_id).first()

    def create(self, db: Session, *, obj_in: AnalysisResultCreate) -> AnalysisResult:
        db_obj = AnalysisResult(
            image_id=obj_in.image_id,
            status=obj_in.status,
            classifications_json={},
            detections_json=[],
            metrics_json={}
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(
        self, db: Session, *, db_obj: AnalysisResult, obj_in: AnalysisResultUpdate
    ) -> AnalysisResult:
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.dict(exclude_unset=True)
            
        for field in update_data:
            if hasattr(db_obj, field):
                setattr(db_obj, field, update_data[field])
                
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

crud_analysis = CRUDAnalysisResult()
