
from pathlib import Path
from ultralytics import YOLO

# Define paths
MODEL_PATH = Path("models/best.pt")
IMAGE_PATH = Path("test_images/road_test.jpg")

# Check whether required files exist
if not MODEL_PATH.exists():
    raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

if not IMAGE_PATH.exists():
    raise FileNotFoundError(
        f"Test image not found: {IMAGE_PATH}\n"
        "Place road_test.jpg inside the test_images folder."
    )

# Load trained model
print("Loading RoadGuard AI model...")
model = YOLO(str(MODEL_PATH))

# Run prediction on GPU
print("Running road damage detection...")

results = model.predict(
    source=str(IMAGE_PATH),
    conf=0.05,
    device=0,
    save=True,
    project="outputs",
    name="low_confidence_test",
    exist_ok=True
)

# Display detection results
print("\n========== DETECTION RESULTS ==========")

for result in results:
    boxes = result.boxes

    if boxes is None or len(boxes) == 0:
        print("No road damage detected.")
    else:
        for box in boxes:
            class_id = int(box.cls[0])
            confidence = float(box.conf[0])
            coordinates = box.xyxy[0].tolist()

            class_name = model.names[class_id]

            print(f"Damage: {class_name}")
            print(f"Confidence: {confidence:.2%}")
            print(f"Bounding box: {coordinates}")
            print("--------------------------------")

print("\nPrediction completed!")
print("Check the outputs/first_prediction folder.")
