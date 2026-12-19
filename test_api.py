
import base64
from pathlib import Path

import requests


# Image to upload
IMAGE_PATH = Path("test_images/road_test.jpg")

# FastAPI endpoint
API_URL = "http://127.0.0.1:8000/predict"

# Check image exists
if not IMAGE_PATH.exists():
    raise FileNotFoundError(
        f"Image not found: {IMAGE_PATH}"
    )

print("Uploading image to RoadGuard AI API...")

# Send image to FastAPI
with IMAGE_PATH.open("rb") as image_file:
    response = requests.post(
        API_URL,
        files={
            "file": (
                IMAGE_PATH.name,
                image_file,
                "image/jpeg"
            )
        },
        timeout=120
    )

# Check API response
response.raise_for_status()

data = response.json()

print("\n========== API RESPONSE ==========")
print("Success:", data["success"])
print("Inspection ID:", data["inspection_id"])
print("Filename:", data["filename"])
print("Device:", data["device"])
print("Total detections:", data["total_detections"])
print("Original Image Path:", data["original_image_path"])
print("Annotated Image Path:", data["annotated_image_path"])

# Print detection details
for detection in data["detections"]:
    print(
        detection["class_name"],
        f'{detection["confidence"]:.2%}'
    )

# Decode Base64 annotated image
image_data = data["annotated_image"]["data"]

if image_data:
    image_bytes = base64.b64decode(image_data)

    output_dir = Path("outputs")
    output_dir.mkdir(exist_ok=True)

    output_path = output_dir / "api_annotated.jpg"
    output_path.write_bytes(image_bytes)

    print("\nAnnotated image saved at:", output_path)

else:
    print("\nNo annotated image received.")

print("\nAPI test completed!")
