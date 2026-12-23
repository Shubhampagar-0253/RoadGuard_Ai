from collections.abc import Iterable, Mapping
from typing import Any

import cv2
import numpy as np
from PIL import Image


def to_yolo_bgr(image: Image.Image) -> np.ndarray:
    return cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2BGR)


def summarize_detections_by_class(
    detections: Iterable[Mapping[str, Any]],
    class_names: Iterable[str]
) -> list[dict[str, Any]]:
    summary = {
        class_name: {
            "class_name": class_name,
            "detection_count": 0,
            "max_confidence": None
        }
        for class_name in class_names
    }

    for detection in detections:
        class_summary = summary[detection["class_name"]]
        confidence = float(detection["confidence"])
        class_summary["detection_count"] += 1

        current_max = class_summary["max_confidence"]
        if current_max is None or confidence > current_max:
            class_summary["max_confidence"] = confidence

    return list(summary.values())
