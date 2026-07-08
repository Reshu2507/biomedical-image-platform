from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List
from pathlib import Path

from app.db.session import get_db
from app.crud.crud_report import crud_report
from app.crud.crud_image import crud_image
from app.crud.crud_analysis import crud_analysis
from app.crud.crud_project import crud_project
from app.schemas.report import ReportResponse, ReportCreate
from app.api.deps import get_current_user
from app.models.user import User
from app.services.report_service import ReportService

router = APIRouter()

@router.post("/image/{image_id}/generate", response_model=ReportResponse)
def generate_report(
    image_id: int,
    report_type: str, # PDF or CSV
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Compiles analysis metrics and exports a PDF clinical sheet or a CSV data sheet.
    """
    image = crud_image.get(db, id=image_id)
    if not image:
        raise HTTPException(status_code=404, detail="Image record not found")
        
    project = crud_project.get(db, id=image.project_id)
    if project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Unauthorized access to image data")

    analysis = crud_analysis.get_by_image(db, image_id=image_id)
    if not analysis or analysis.status != "completed":
        raise HTTPException(status_code=400, detail="Cannot generate report on incomplete analysis")

    rep_type = report_type.upper()
    if rep_type not in ["PDF", "CSV"]:
        raise HTTPException(status_code=400, detail="Report type must be PDF or CSV")

    # Construct file names
    ext = ".pdf" if rep_type == "PDF" else ".csv"
    save_filename = f"report_{image.filename.split('.')[0]}_{analysis.id}{ext}"
    
    try:
        if rep_type == "PDF":
            filepath = ReportService.generate_pdf_report(image, analysis, save_filename)
        else:
            filepath = ReportService.generate_csv_report(analysis, save_filename)

        report_in = ReportCreate(
            name=f"Analysis Report ({rep_type}) - {image.original_filename}",
            type=rep_type,
            filepath=filepath,
            project_id=image.project_id,
            generated_by_id=current_user.id
        )
        return crud_report.create(db, obj_in=report_in)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate report: {str(e)}")

@router.get("/project/{project_id}", response_model=List[ReportResponse])
def read_project_reports(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Lists all report records indexed under a project.
    """
    project = crud_project.get(db, id=project_id)
    if not project or project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    return crud_report.get_multi_by_project(db, project_id=project_id)

@router.get("/{report_id}/download")
def download_report_file(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Retrieves the physical report file for download.
    """
    report = crud_report.get(db, id=report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report record not found")
        
    project = crud_project.get(db, id=report.project_id)
    if project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    path = Path(report.filepath)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Physical report file missing on disk")

    return FileResponse(
        str(path),
        media_type="application/octet-stream",
        filename=path.name
    )
