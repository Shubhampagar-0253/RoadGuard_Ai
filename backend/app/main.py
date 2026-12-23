
import base64
from pathlib import Path
from io import BytesIO

import cv2
import torch
import uuid

from PIL import Image, UnidentifiedImageError
from backend.app.routers.inspections import router as inspections_router
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from backend.app.routers.analytics import router as analytics_router
from ultralytics import YOLO

from backend.app.database import get_db, engine, Base
from backend.app.models import Inspection
from backend.app.predictions import (
    summarize_detections_by_class,
    to_yolo_bgr
)

# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

app = FastAPI(
    title="RoadGuard AI API",
    description="AI-powered Road Damage Detection and Inspection Platform",
    version="1.0.0"
)
app.include_router(analytics_router)
app.include_router(inspections_router)
BASE_DIR = Path(__file__).resolve().parents[2]
MODEL_PATH = BASE_DIR / "models" / "best.pt"
UPLOAD_DIR = BASE_DIR / "uploads"
ORIGINAL_DIR = UPLOAD_DIR / "original"
ANNOTATED_DIR = UPLOAD_DIR / "annotated"

ORIGINAL_DIR.mkdir(parents=True, exist_ok=True)
ANNOTATED_DIR.mkdir(parents=True, exist_ok=True)

CONFIDENCE_THRESHOLD = 0.01
MAX_IMAGE_SIZE = 10 * 1024 * 1024

DEVICE = 0 if torch.cuda.is_available() else "cpu"
DEVICE_NAME = "cuda:0" if torch.cuda.is_available() else "cpu"

# Create database tables if they do not exist.
Base.metadata.create_all(bind=engine)

# ==========================================
# 2. LOAD TRAINED YOLO MODEL
# ==========================================

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"YOLO model not found: {MODEL_PATH}"
    )

print("Loading RoadGuard AI YOLO model...")

model = YOLO(str(MODEL_PATH))

print("YOLO model loaded successfully!")
print("Model classes:", model.names)
print("Inference device:", DEVICE_NAME)


# ==========================================
# 3. ROOT ENDPOINT
# ==========================================

@app.get("/")
def home():
    return {
        "message": "Welcome to RoadGuard AI API",
        "project": "RoadGuard AI",
        "status": "Running"
    }


# ==========================================
# 4. HEALTH CHECK ENDPOINT
# ==========================================

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "device": DEVICE_NAME,
        "model_path": str(MODEL_PATH),
        "classes": model.names
    }


# ==========================================
# 5. ROAD DAMAGE PREDICTION ENDPOINT
# ==========================================

@app.post("/predict")
def predict_road_damage(
    file: UploadFile = File(...),
    confidence_threshold: float = Query(
        CONFIDENCE_THRESHOLD,
        ge=0.01,
        le=1.0
    ),
    db: Session = Depends(get_db)
):

    # --------------------------------------
    # A. Validate file type
    # --------------------------------------

    allowed_types = [
        "image/jpeg",
        "image/png",
        "image/webp"
    ]

    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Only JPEG, PNG and WEBP images are allowed."
        )

    # --------------------------------------
    # B. Read uploaded image
    # --------------------------------------

    contents = file.file.read()

    if not contents:
        raise HTTPException(
            status_code=400,
            detail="Uploaded image is empty."
        )

    if len(contents) > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image size must not exceed 10 MB."
        )

    # --------------------------------------
    # C. Validate and convert image
    # --------------------------------------

    try:
        with Image.open(BytesIO(contents)) as img:
            img.verify()

        with Image.open(BytesIO(contents)) as img:
            image = img.convert("RGB")

    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(
            status_code=400,
            detail="Invalid or corrupted image."
        )

    width, height = image.size
    # Generate a unique filename to prevent overwriting
    image_id = uuid.uuid4().hex

    extension_map = {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp"
    }

    extension = extension_map[file.content_type]

    original_path = ORIGINAL_DIR / f"{image_id}{extension}"

    # Save the original uploaded file
    original_path.write_bytes(contents)

    original_relative_path = original_path.relative_to(
        BASE_DIR
    ).as_posix()

    image_array = to_yolo_bgr(image)

    # --------------------------------------
    # D. Run YOLO inference
    # --------------------------------------

    results = model.predict(
        source=image_array,
        conf=confidence_threshold,
        device=DEVICE,
        classes=None,
        agnostic_nms=False,
        verbose=False
    )

    # --------------------------------------
    # E. Extract detection information
    # --------------------------------------

    detections = []

    for result in results:

        boxes = result.boxes

        if boxes is not None:

            for box in boxes:

                class_id = int(box.cls[0].item())

                class_name = model.names[class_id]

                confidence = float(box.conf[0].item())

                coordinates = box.xyxy[0].tolist()

                detection = {
                    "class_id": class_id,
                    "class_name": class_name,
                    "confidence": round(confidence, 4),
                    "bounding_box": {
                        "x1": round(coordinates[0], 2),
                        "y1": round(coordinates[1], 2),
                        "x2": round(coordinates[2], 2),
                        "y2": round(coordinates[3], 2)
                    }
                }

                detections.append(detection)

    class_summary = summarize_detections_by_class(
        detections,
        model.names.values()
    )

    # --------------------------------------
    # F. Generate annotated image
    # --------------------------------------

    annotated_image_base64 = None
    annotated_relative_path = None

    if results:

        annotated_image = results[0].plot()

        success, buffer = cv2.imencode(
            ".jpg",
            annotated_image
        )
        annotated_path = ANNOTATED_DIR / f"{image_id}.jpg"

        if not success:
            raise HTTPException(
                status_code=500,
                detail="Could not encode annotated image."
            )

        try:
            annotated_path.write_bytes(buffer.tobytes())
        except OSError as error:
            raise HTTPException(
                status_code=500,
                detail="Could not save annotated image."
            ) from error

        annotated_relative_path = annotated_path.relative_to(
            BASE_DIR
        ).as_posix()

        annotated_image_base64 = base64.b64encode(
            buffer.tobytes()
        ).decode("utf-8")

    # --------------------------------------
    # G. Save inspection into SQLite
    # --------------------------------------

    inspection = Inspection(
        filename=file.filename or "unknown",
        image_width=width,
        image_height=height,
        total_detections=len(detections),
        confidence_threshold=confidence_threshold,
        device=DEVICE_NAME,
        detections=detections,
        original_image_path=original_relative_path,
        annotated_image_path=annotated_relative_path
    )

    try:
        db.add(inspection)
        db.commit()
        db.refresh(inspection)

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not save inspection to database."
        )

    # --------------------------------------
    # H. Return API response
    # --------------------------------------

    return {
        "success": True,
        "inspection_id": inspection.id,
        "filename": file.filename,

        "image_dimensions": {
            "width": width,
            "height": height
        },

        "confidence_threshold": confidence_threshold,
        "device": DEVICE_NAME,

        "total_detections": len(detections),
        "detections": detections,
        "class_summary": class_summary,
        "original_image_path": original_relative_path,
        "annotated_image_path": annotated_relative_path,
        "annotated_image": {
            "format": "jpeg",
            "encoding": "base64",
            "data": annotated_image_base64
        }
    }
