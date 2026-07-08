from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Response
from sqlalchemy.orm import Session
from typing import List
from pathlib import Path
import cv2

from app.db.session import get_db
from app.crud.crud_training import crud_training
from app.schemas.training import TrainingSessionResponse, TrainingSessionCreate
from app.api.deps import get_current_user, get_researcher_or_admin
from app.models.user import User
from app.services.training_service import TrainingService
from app.core.config import settings

router = APIRouter()

@router.post("/", response_model=TrainingSessionResponse)
def trigger_training(
    session_in: TrainingSessionCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_researcher_or_admin)
):
    """
    Triggers a model comparative training simulation job as a background thread task.
    """
    # Create database entry
    session = crud_training.create(db, obj_in=session_in)
    
    # Run the background training pipeline
    background_tasks.add_task(TrainingService.run_training_session, session.id)
    
    return session

@router.get("/", response_model=List[TrainingSessionResponse])
def read_training_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100
):
    """
    Lists all model comparative training session histories.
    """
    return crud_training.get_multi(db, skip=skip, limit=limit)

@router.get("/{session_id}", response_model=TrainingSessionResponse)
def read_training_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Retrieves comparative statistics and curves for a specific training session.
    """
    session = crud_training.get(db, id=session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Training session not found")
    return session

@router.get("/{session_id}/curves-plot")
def read_training_curves_plot(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Streams the publication-ready loss/accuracy plot generated for the training session.
    """
    session = crud_training.get(db, id=session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Training session not found")
        
    plot_file = settings.REPORT_DIR / "plots" / f"session_{session_id}_curves.png"
    if not plot_file.exists():
        raise HTTPException(status_code=404, detail="Plot file not generated or training is still running")
        
    img = cv2.imread(str(plot_file))
    _, encoded = cv2.imencode(".png", img)
    return Response(content=encoded.tobytes(), media_type="image/png")
