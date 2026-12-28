from pathlib import Path
from ultralytics import YOLO
from PIL import Image
import os

BACKEND_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = Path(os.getenv("YOLO_MODEL_PATH", str(BACKEND_DIR / "models" / "yolo11n.pt")))
CONFIDENCE_THRESHOLD = float(os.getenv("YOLO_CONFIDENCE", "0.35"))

_model = None

def get_model():
    """Load YOLO once per API process and reuse it for later requests."""
    global _model
    if _model is None:
        if not MODEL_PATH.is_file():
            raise FileNotFoundError(
                f"YOLO weights not found: {MODEL_PATH}. "
                "Copy yolo11n.pt into Backend/models/ or set YOLO_MODEL_PATH."
            )
        _model = YOLO(str(MODEL_PATH))
    return _model

def detect_image(image_path: str) -> dict:
    model = get_model()
    results = model.predict(
        source=image_path,
        conf=CONFIDENCE_THRESHOLD,
        verbose=False,
        save=False,
    )
    result = results[0]
    detections = []

    if result.boxes is not None:
        for box in result.boxes:
            class_id = int(box.cls[0].item())
            confidence = float(box.conf[0].item())
            x1, y1, x2, y2 = [round(float(value), 2) for value in box.xyxy[0].tolist()]
            detections.append({
                "class_id": class_id,
                "class_name": str(result.names[class_id]),
                "confidence": round(confidence, 4),
                "bbox": {"x1": x1, "y1": y1, "x2": x2, "y2": y2},
            })

    annotated_dir = BACKEND_DIR / "uploads" / "annotated"
    annotated_dir.mkdir(parents=True, exist_ok=True)
    annotated_path = annotated_dir / f"incident_{Path(image_path).stem}_detected.jpg"

    # Ultralytics result.plot() returns a BGR numpy array.
    annotated_bgr = result.plot()
    Image.fromarray(annotated_bgr[:, :, ::-1]).save(annotated_path, format="JPEG", quality=90)

    return {
        "model_name": MODEL_PATH.name,
        "confidence_threshold": CONFIDENCE_THRESHOLD,
        "image_width": int(result.orig_shape[1]),
        "image_height": int(result.orig_shape[0]),
        "detections": detections,
        "annotated_relative_path": str(annotated_path.relative_to(BACKEND_DIR)).replace("\\", "/"),
    }
