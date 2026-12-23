
from collections import Counter, defaultdict
from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models import Inspection

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)

DAMAGE_CLASSES = ["D00", "D10", "D20", "D40"]


@router.get("/")
def get_analytics(db: Session = Depends(get_db)):

    inspections = (
        db.query(Inspection)
        .order_by(Inspection.inspected_at.asc())
        .all()
    )

    total_inspections = len(inspections)
    total_detections = 0

    class_counts = Counter({
        class_name: 0
        for class_name in DAMAGE_CLASSES
    })

    daily_inspections = defaultdict(int)
    confidence_values = []

    for inspection in inspections:

        detections = inspection.detections or []

        total_detections += len(detections)

        if inspection.inspected_at:
            inspection_date = inspection.inspected_at.date().isoformat()
            daily_inspections[inspection_date] += 1

        for detection in detections:

            class_name = detection.get("class_name")

            if class_name in class_counts:
                class_counts[class_name] += 1

            confidence = detection.get("confidence")

            if confidence is not None:
                confidence_values.append(float(confidence))

    average_detections = (
        total_detections / total_inspections
        if total_inspections > 0 else 0
    )

    most_detected_class = (
        class_counts.most_common(1)[0][0]
        if total_detections > 0 else None
    )

    average_confidence = (
        sum(confidence_values) / len(confidence_values)
        if confidence_values else 0
    )

    return {
        "success": True,
        "summary": {
            "total_inspections": total_inspections,
            "total_detections": total_detections,
            "average_detections_per_inspection": round(
                average_detections, 2
            ),
            "most_detected_class": most_detected_class,
            "average_confidence": round(average_confidence, 4)
        },
        "class_distribution": [
            {
                "class_name": class_name,
                "count": class_counts[class_name]
            }
            for class_name in DAMAGE_CLASSES
        ],
        "daily_inspections": [
            {
                "date": inspection_date,
                "count": count
            }
            for inspection_date, count in sorted(
                daily_inspections.items()
            )
        ]
    }
