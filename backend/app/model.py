
from pathlib import Path

import torch
from ultralytics import YOLO


# Find the project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# YOLO model path
MODEL_PATH = BASE_DIR / "models" / "best.pt"

# Select GPU if available, otherwise CPU
DEVICE = "cuda:0" if torch.cuda.is_available() else "cpu"

# Confidence threshold for initial testing
CONFIDENCE_THRESHOLD = 0.05


def load_model():
    """Load the trained YOLO model."""

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"YOLO model not found at: {MODEL_PATH}"
        )

    print("Loading RoadGuard AI YOLO model...")

    model = YOLO(str(MODEL_PATH))
    model.to(DEVICE)

    print("YOLO model loaded successfully!")
    print("Device:", DEVICE)
    print("Classes:", model.names)

    return model


# Load model once when the module is imported
model = load_model()


def predict_image(image, confidence=CONFIDENCE_THRESHOLD):
    """
    Run YOLO prediction on an image.

    Args:
        image: OpenCV image in BGR format.
        confidence: Minimum detection confidence.

    Returns:
        List of detected objects.
    """

    results = model.predict(
        source=image,
        conf=confidence,
        device=0 if DEVICE == "cuda:0" else "cpu",
        verbose=False
    )

    detections = []

    for result in results:

        if result.boxes is None:
            continue

        for box in result.boxes:

            class_id = int(box.cls[0].item())
            confidence_score = float(box.conf[0].item())
            coordinates = box.xyxy[0].tolist()

            detection = {
                "class_id": class_id,
                "class_name": model.names[class_id],
                "confidence": round(confidence_score, 4),
                "bounding_box": {
                    "x1": round(coordinates[0], 2),
                    "y1": round(coordinates[1], 2),
                    "x2": round(coordinates[2], 2),
                    "y2": round(coordinates[3], 2)
                }
            }

            detections.append(detection)

    return detections
