import unittest

from PIL import Image

from backend.app.predictions import (
    summarize_detections_by_class,
    to_yolo_bgr
)


class DetectionSummaryTests(unittest.TestCase):
    def test_rgb_image_is_converted_to_bgr_for_yolo(self):
        image = Image.new("RGB", (1, 1), color=(255, 0, 0))

        model_input = to_yolo_bgr(image)

        self.assertEqual(model_input.tolist(), [[[0, 0, 255]]])

    def test_summary_includes_all_classes_and_counts_multiple_classes(self):
        detections = [
            {"class_name": "D40", "confidence": 0.8},
            {"class_name": "D20", "confidence": 0.6},
            {"class_name": "D40", "confidence": 0.9}
        ]

        summary = summarize_detections_by_class(
            detections,
            ["D00", "D10", "D20", "D40"]
        )

        self.assertEqual(
            summary,
            [
                {
                    "class_name": "D00",
                    "detection_count": 0,
                    "max_confidence": None
                },
                {
                    "class_name": "D10",
                    "detection_count": 0,
                    "max_confidence": None
                },
                {
                    "class_name": "D20",
                    "detection_count": 1,
                    "max_confidence": 0.6
                },
                {
                    "class_name": "D40",
                    "detection_count": 2,
                    "max_confidence": 0.9
                }
            ]
        )


if __name__ == "__main__":
    unittest.main()
