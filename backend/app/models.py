
# ==========================================
# ROADGUARD AI - INSPECTION DATABASE MODEL
# ==========================================

from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    JSON
)

from backend.app.database import Base


# Create Inspection table
class Inspection(Base):

    __tablename__ = "inspections"

    # Unique inspection ID
    id = Column(Integer, primary_key=True, index=True)

    # Uploaded image information
    filename = Column(String(255), nullable=False)
    image_width = Column(Integer, nullable=False)
    image_height = Column(Integer, nullable=False)

    # Permanent image storage paths
    original_image_path = Column(String(500), nullable=True)
    annotated_image_path = Column(String(500), nullable=True)

    # Inspection information
    inspected_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Prediction information
    total_detections = Column(Integer, default=0)
    confidence_threshold = Column(Float, nullable=False)
    device = Column(String(50), nullable=False)

    # Store all YOLO detections as JSON
    detections = Column(JSON, nullable=False)
