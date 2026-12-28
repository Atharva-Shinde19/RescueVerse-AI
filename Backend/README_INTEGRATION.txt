# RescueVerse AI — YOLO + PostgreSQL integration patch

This patch is designed for the FastAPI scaffold previously provided in this conversation.

## Before replacing files
1. Back up your current `Backend/app/main.py` and `Backend/app/models.py`.
2. Confirm `Backend/app/database.py` uses your PostgreSQL connection string.
3. Keep your existing `schemas.py`, `seed.py`, database credentials and `.venv`.

## Copy these files
Copy:
- `app/main.py` → replace `Backend/app/main.py`
- `app/models.py` → replace `Backend/app/models.py`
- `app/yolo_service.py` → add `Backend/app/yolo_service.py`

This version preserves the scaffold's mission, image upload, dashboard, and mission status APIs, and adds detection storage and routes.

## Model weights
Create `Backend/models/` and put your tested `yolo11n.pt` there:
`Backend/models/yolo11n.pt`

The service loads that exact path by default.

## Install dependencies in the active backend venv
```powershell
python -m pip install ultralytics pillow
```

Ensure `requirements.txt` contains:
```text
ultralytics
Pillow
psycopg[binary]
```
Keep your existing FastAPI and SQLAlchemy dependencies.

## Database
The new `detection_results` table is created by `Base.metadata.create_all()` at startup. This adds a new table; it does not migrate or alter existing tables. Your existing PostgreSQL database and mission/image records remain in place.

## Start
```powershell
python -m uvicorn app.main:app --reload
```

## Test
1. Open `http://127.0.0.1:8000/docs`.
2. Use `GET /api/incidents` to get an uploaded image ID.
3. Use `POST /api/incidents/{incident_id}/analyze` to run/re-run inference.
4. Use `GET /api/incidents/{incident_id}/analysis` to retrieve saved output.
5. Use `GET /api/detections` to list saved detections.
6. Uploading a new image through `POST /api/incidents/upload` now triggers YOLO automatically.

The upload response includes detections and `annotated_image_url`. The annotated file is served through the existing `/uploads` static mount.

## Notes
- Inference is synchronous for this first local integration. A slow model can make the upload request take longer. Move inference to a background worker/queue before production.
- The model is general-purpose COCO pretrained YOLO11n. It can detect common classes such as person, car, bus and truck. It does not determine injury, entrapment, consciousness, or rescue priority.
- All model output is experimental and requires operator verification. Do not use it as the sole basis for dispatch, triage or rescue decisions.
- For real field use, evaluate with representative disaster-scene data and approved human-reviewed procedures.
