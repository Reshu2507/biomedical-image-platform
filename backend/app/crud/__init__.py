from app.crud.crud_user import crud_user
from app.crud.crud_project import crud_project
from app.crud.crud_image import crud_image
from app.crud.crud_analysis import crud_analysis
from app.crud.crud_training import crud_training
from app.crud.crud_report import crud_report

__all__ = [
    "crud_user",
    "crud_project",
    "crud_image",
    "crud_analysis",
    "crud_training",
    "crud_report"
]
