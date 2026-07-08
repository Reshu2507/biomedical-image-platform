from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.image import Image
from app.schemas.image import ImageCreate

class CRUDImage:
    def get(self, db: Session, id: int) -> Optional[Image]:
        return db.query(Image).filter(Image.id == id).first()

    def get_multi_by_project(
        self, db: Session, *, project_id: int, skip: int = 0, limit: int = 100
    ) -> List[Image]:
        return (
            db.query(Image)
            .filter(Image.project_id == project_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def create(self, db: Session, *, obj_in: ImageCreate) -> Image:
        db_obj = Image(
            filename=obj_in.filename,
            original_filename=obj_in.original_filename,
            filepath=obj_in.filepath,
            format=obj_in.format,
            modality=obj_in.modality,
            width=obj_in.width,
            height=obj_in.height,
            metadata_json=obj_in.metadata_json,
            project_id=obj_in.project_id,
            uploaded_by_id=obj_in.uploaded_by_id
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def remove(self, db: Session, *, id: int) -> Image:
        obj = db.query(Image).get(id)
        if obj:
            db.delete(obj)
            db.commit()
        return obj

crud_image = CRUDImage()
