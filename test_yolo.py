
import torch
from ultralytics import YOLO

print("Loading RoadGuard AI model...")

# Load the trained YOLO checkpoint
model = YOLO("models/best.pt")

# Move the model to NVIDIA GPU
model.to("cuda:0")

print("\nModel loaded successfully!")
print("Model classes:", model.names)
print("Model device:", next(model.model.parameters()).device)
print("GPU:", torch.cuda.get_device_name(0))
print("CUDA available:", torch.cuda.is_available())

print("\nRoadGuard AI model is ready for inference!")
