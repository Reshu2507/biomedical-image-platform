from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, func
from sqlalchemy.orm import relationship
from app.db.base_class import Base

class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(Integer, primary_key=True, index=True)
    image_id = Column(Integer, ForeignKey("images.id", ondelete="CASCADE"), unique=True, nullable=False)
    status = Column(String, default="pending", nullable=False) # pending, processing, completed, failed
    preprocessed_filepath = Column(String, nullable=True)
    segmentation_filepath = Column(String, nullable=True)
    explainability_filepath = Column(String, nullable=True)
    
    # Quantitative and predictions outputs
    classifications_json = Column(JSON, default={}, nullable=False) # Probabilities/Labels
    detections_json = Column(JSON, default=[], nullable=False) # Bounding boxes [[ymin, xmin, ymax, xmax, label, score]]
    metrics_json = Column(JSON, default={}, nullable=False) # Quantitative measurements
    
    error_message = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    image = relationship("Image", back_populates="analysis_result")
