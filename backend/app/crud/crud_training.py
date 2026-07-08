from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.training import TrainingSession
from app.schemas.training import TrainingSessionCreate

class CRUDTrainingSession:
    def get(self, db: Session, id: int) -> Optional[TrainingSession]:
        return db.query(TrainingSession).filter(TrainingSession.id == id).first()

    def get_multi(
        self, db: Session, *, skip: int = 0, limit: int = 100
    ) -> List[TrainingSession]:
        return db.query(TrainingSession).offset(skip).limit(limit).all()

    def create(self, db: Session, *, obj_in: TrainingSessionCreate) -> TrainingSession:
        db_obj = TrainingSession(
            dataset_name=obj_in.dataset_name,
            architecture=obj_in.architecture,
            epochs=obj_in.epochs,
            status="pending",
            metrics_log=[],
            confusion_matrix={},
            roc_curve={},
            precision_recall_curve={}
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(
        self, db: Session, *, db_obj: TrainingSession, obj_in: dict
    ) -> TrainingSession:
        for field in obj_in:
            if hasattr(db_obj, field):
                setattr(db_obj, field, obj_in[field])
                
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

crud_training = CRUDTrainingSession()
