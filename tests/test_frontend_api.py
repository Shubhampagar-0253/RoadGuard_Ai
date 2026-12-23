import unittest
from unittest.mock import Mock, patch

from frontend.utils.api import APIError, get_json, inspect_image


class FrontendAPITests(unittest.TestCase):
    @patch("frontend.utils.api.requests.request")
    def test_inspect_image_sends_upload_and_returns_result(self, request):
        response = Mock()
        response.ok = True
        response.json.return_value = {
            "success": True,
            "inspection_id": 12,
            "detections": []
        }
        request.return_value = response

        result = inspect_image(
            "road.jpg",
            b"image-bytes",
            "image/jpeg",
            confidence_threshold=0.01
        )

        self.assertEqual(result["inspection_id"], 12)
        args, kwargs = request.call_args
        self.assertEqual(args[0], "POST")
        self.assertTrue(args[1].endswith("/predict"))
        self.assertEqual(
            kwargs["files"]["file"],
            ("road.jpg", b"image-bytes", "image/jpeg")
        )
        self.assertEqual(kwargs["params"], {"confidence_threshold": 0.01})
        self.assertEqual(kwargs["timeout"], 120)

    @patch("frontend.utils.api.requests.request")
    def test_get_json_surfaces_backend_validation_errors(self, request):
        response = Mock()
        response.ok = False
        response.status_code = 413
        response.json.return_value = {"detail": "Image too large"}
        request.return_value = response

        with self.assertRaisesRegex(APIError, "Image too large"):
            get_json("/health")


if __name__ == "__main__":
    unittest.main()
