from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models import Inspection

router = APIRouter(
    prefix="/inspections",
    tags=["Inspection History"]
)

BASE_DIR = Path(__file__).resolve().parents[3]


@router.get("/")
def get_inspections(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    inspections = (
        db.query(Inspection)
        .order_by(Inspection.id.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    total = db.query(Inspection).count()

    return {
        "success": True,
        "total": total,
        "skip": skip,
        "limit": limit,
        "inspections": [
            {
                "id": item.id,
                "filename": item.filename,
                "inspected_at": (
                    item.inspected_at.isoformat()
                    if item.inspected_at else None
                ),
                "total_detections": item.total_detections,
                "confidence_threshold": item.confidence_threshold,
                "device": item.device,
                "original_image_path": item.original_image_path,
                "annotated_image_path": item.annotated_image_path,
                "detections": item.detections
            }
            for item in inspections
        ]
    }


@router.get("/{inspection_id}")
def get_inspection(
    inspection_id: int,
    db: Session = Depends(get_db)
):
    inspection = (
        db.query(Inspection)
        .filter(Inspection.id == inspection_id)
        .first()
    )

    if inspection is None:
        raise HTTPException(
            status_code=404,
            detail="Inspection not found"
        )

    return {
        "success": True,
        "inspection": {
            "id": inspection.id,
            "filename": inspection.filename,
            "image_width": inspection.image_width,
            "image_height": inspection.image_height,
            "inspected_at": (
                inspection.inspected_at.isoformat()
                if inspection.inspected_at else None
            ),
            "total_detections": inspection.total_detections,
            "confidence_threshold": inspection.confidence_threshold,
            "device": inspection.device,
            "original_image_path": inspection.original_image_path,
            "annotated_image_path": inspection.annotated_image_path,
            "detections": inspection.detections
        }
    }


def get_image_response(
    inspection_id: int,
    image_type: str,
    db: Session
):
    inspection = (
        db.query(Inspection)
        .filter(Inspection.id == inspection_id)
        .first()
    )

    if inspection is None:
        raise HTTPException(status_code=404, detail="Inspection not found")

    relative_path = (
        inspection.original_image_path
        if image_type == "original"
        else inspection.annotated_image_path
    )

    if not relative_path:
        raise HTTPException(
            status_code=404,
            detail=f"{image_type.capitalize()} image is not available"
        )

    image_path = (BASE_DIR / relative_path).resolve()

    if not image_path.is_relative_to(BASE_DIR.resolve()):
        raise HTTPException(status_code=400, detail="Invalid image path")

    if not image_path.is_file():
        raise HTTPException(status_code=404, detail="Image file not found")

    return FileResponse(image_path)


@router.get("/{inspection_id}/images/original")
def get_original_image(
    inspection_id: int,
    db: Session = Depends(get_db)
):
    return get_image_response(inspection_id, "original", db)


@router.get("/{inspection_id}/images/annotated")
def get_annotated_image(
    inspection_id: int,
    db: Session = Depends(get_db)
):
    return get_image_response(inspection_id, "annotated", db)