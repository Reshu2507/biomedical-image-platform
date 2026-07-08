from sqlalchemy import Column, Integer, String, DateTime, JSON, func
from app.db.base_class import Base

class TrainingSession(Base):
    __tablename__ = "training_sessions"

    id = Column(Integer, primary_key=True, index=True)
    dataset_name = Column(String, nullable=False) # Retinal OCT, Brain MRI, Histopathology, etc.
    architecture = Column(String, nullable=False) # ResNet18, ViT, U-Net, etc.
    epochs = Column(Integer, default=10, nullable=False)
    status = Column(String, default="pending", nullable=False) # pending, running, completed, failed
    
    # Progress and final evaluation metrics
    metrics_log = Column(JSON, default=[], nullable=False) # List of metrics per epoch
    confusion_matrix = Column(JSON, default={}, nullable=False) # Confusion matrix layout
    roc_curve = Column(JSON, default={}, nullable=False) # ROC curve points
    precision_recall_curve = Column(JSON, default={}, nullable=False) # PR curve points
    
    model_filepath = Column(String, nullable=True)
    error_message = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
