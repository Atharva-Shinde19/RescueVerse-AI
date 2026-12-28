
from ultralytics import YOLO
import sys
import os

# Load model
model = YOLO("yolo11n.pt")

# Get image path from terminal
if len(sys.argv) < 2:
    print("Usage: python test_yolo.py path/to/image.jpg")
    sys.exit(1)

image_path = sys.argv[1]

if not os.path.exists(image_path):
    print("Image not found:", image_path)
    sys.exit(1)

print("Running YOLO detection...")

# Run inference
results = model.predict(
    source=image_path,
    conf=0.35,
    save=True
)

# Display detections
for result in results:
    for box in result.boxes:
        class_id = int(box.cls[0])
        confidence = float(box.conf[0])

        print(
            f"Detected: {model.names[class_id]} "
            f"| Confidence: {confidence:.2%}"
        )

print("\nDetection completed!")
print("Check the runs/detect/predict folder for output.")
