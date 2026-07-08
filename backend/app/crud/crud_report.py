from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.report import Report
from app.schemas.report import ReportCreate

class CRUDReport:
    def get(self, db: Session, id: int) -> Optional[Report]:
        return db.query(Report).filter(Report.id == id).first()

    def get_multi_by_project(
        self, db: Session, *, project_id: int, skip: int = 0, limit: int = 100
    ) -> List[Report]:
        return (
            db.query(Report)
            .filter(Report.project_id == project_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def create(self, db: Session, *, obj_in: ReportCreate) -> Report:
        db_obj = Report(
            name=obj_in.name,
            type=obj_in.type,
            filepath=obj_in.filepath,
            project_id=obj_in.project_id,
            generated_by_id=obj_in.generated_by_id
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def remove(self, db: Session, *, id: int) -> Report:
        obj = db.query(Report).get(id)
        if obj:
            db.delete(obj)
            db.commit()
        return obj

crud_report = CRUDReport()
