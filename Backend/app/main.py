from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import desc

from .database import Base, engine, get_db
from .models import Mission, IncidentImage, DetectionResult
from .schemas import MissionCreate, MissionOut
from .seed import seed_missions
from .yolo_service import detect_image
from .team_communication import router as team_router

BACKEND_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BACKEND_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
(UPLOAD_DIR / "annotated").mkdir(parents=True, exist_ok=True)

# Creates newly-added tables such as detection_results.
# It does not alter existing table schemas.
Base.metadata.create_all(bind=engine)

with next(get_db()) as db:
    seed_missions(db)

app = FastAPI(
    title="RescueVerse AI API",
    description="Backend API for RescueVerse AI operations dashboard and field application.",
    version="1.1.0",
)

app.include_router(team_router)

app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"name": "RescueVerse AI API", "status": "running", "docs": "/docs"}


@app.get("/api/health")
def health():
    return {"status": "operational", "service": "rescueverse-backend", "database": "PostgreSQL configured"}


@app.get("/api/dashboard/overview")
def dashboard_overview(db: Session = Depends(get_db)):
    all_missions = db.query(Mission).all()
    active = [m for m in all_missions if m.status.lower() == "active"]
    standby = [m for m in all_missions if m.status.lower() == "standby"]
    completed = [m for m in all_missions if m.status.lower() == "completed"]
    return {
        "total_missions": len(all_missions),
        "active_missions": len(active),
        "teams_deployed": len(active),
        "teams_on_standby": len(standby),
        "victims_detected": sum(m.victims_detected for m in all_missions),
        "critical_alerts": sum(1 for m in active if m.priority.lower() == "critical"),
        "completed_missions": len(completed),
    }


@app.get("/api/missions", response_model=list[MissionOut])
def list_missions(status: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Mission).order_by(desc(Mission.id))
    if status:
        query = query.filter(Mission.status.ilike(status))
    return query.all()


@app.post("/api/missions", response_model=MissionOut, status_code=201)
def create_mission(payload: MissionCreate, db: Session = Depends(get_db)):
    if db.query(Mission).filter_by(mission_code=payload.mission_code).first():
        raise HTTPException(status_code=409, detail="Mission code already exists")
    mission = Mission(**payload.model_dump())
    db.add(mission)
    db.commit()
    db.refresh(mission)
    return mission


@app.get("/api/missions/{mission_code}", response_model=MissionOut)
def get_mission(mission_code: str, db: Session = Depends(get_db)):
    mission = db.query(Mission).filter_by(mission_code=mission_code).first()
    if not mission:
        raise HTTPException(status_code=404, detail="Mission not found")
    return mission


@app.patch("/api/missions/{mission_code}/status")
def update_mission_status(mission_code: str, status: str, db: Session = Depends(get_db)):
    allowed = {"Active", "Standby", "Completed", "Cancelled"}
    if status not in allowed:
        raise HTTPException(status_code=400, detail=f"Status must be one of: {', '.join(sorted(allowed))}")
    mission = db.query(Mission).filter_by(mission_code=mission_code).first()
    if not mission:
        raise HTTPException(status_code=404, detail="Mission not found")
    mission.status = status
    db.commit()
    return {"message": "Mission status updated", "mission_code": mission_code, "status": status}


def run_and_store_detection(incident: IncidentImage, db: Session):
    """Run YOLO and persist structured output in PostgreSQL."""
    image_path = BACKEND_DIR / incident.stored_path
    result = detect_image(str(image_path))

    saved = DetectionResult(
        incident_id=incident.id,
        mission_code=incident.mission_code,
        model_name=result["model_name"],
        detection_count=len(result["detections"]),
        detections=result["detections"],
        annotated_path=result["annotated_relative_path"],
        confidence_threshold=result["confidence_threshold"],
    )
    incident.processing_status = "processed"
    db.add(saved)
    db.commit()
    db.refresh(saved)
    return saved, result


@app.post("/api/incidents/upload", status_code=201)
async def upload_incident_image(
    mission_code: str = Form(...),
    latitude: float | None = Form(None),
    longitude: float | None = Form(None),
    description: str | None = Form(None),
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    mission = db.query(Mission).filter_by(mission_code=mission_code).first()
    if not mission:
        raise HTTPException(status_code=404, detail="Mission not found")

    allowed_types = {"image/jpeg", "image/png", "image/webp"}
    if image.content_type not in allowed_types:
        raise HTTPException(status_code=415, detail="Only JPG, PNG and WEBP images are accepted")

    suffix = Path(image.filename or "upload.jpg").suffix.lower() or ".jpg"
    if suffix not in {".jpg", ".jpeg", ".png", ".webp"}:
        raise HTTPException(status_code=415, detail="Unsupported image extension")

    content = await image.read()
    if len(content) > 15 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Image exceeds 15 MB limit")

    filename = f"{uuid4().hex}{suffix}"
    destination = UPLOAD_DIR / filename
    destination.write_bytes(content)

    incident = IncidentImage(
        mission_code=mission_code,
        filename=image.filename or filename,
        stored_path=f"uploads/{filename}",
        latitude=latitude,
        longitude=longitude,
        description=description,
        processing_status="pending",
    )
    db.add(incident)
    db.commit()
    db.refresh(incident)

    # First integration: synchronous inference during upload.
    # If inference fails, preserve the uploaded image and report the error.
    try:
        saved, result = run_and_store_detection(incident, db)
        return {
            "message": "Image uploaded and analyzed successfully",
            "image_id": incident.id,
            "mission_code": mission_code,
            "processing_status": "processed",
            "image_url": f"/uploads/{filename}",
            "annotated_image_url": f"/uploads/{result['annotated_relative_path'].replace('uploads/', '')}",
            "model": saved.model_name,
            "detection_count": saved.detection_count,
            "detections": saved.detections,
            "warning": "Experimental object detections only. Human verification is required; do not use as the sole basis for rescue or triage decisions.",
        }
    except Exception as exc:
        incident.processing_status = "failed"
        db.commit()
        return {
            "message": "Image uploaded, but AI processing failed",
            "image_id": incident.id,
            "mission_code": mission_code,
            "processing_status": "failed",
            "image_url": f"/uploads/{filename}",
            "processing_error": str(exc),
        }


@app.post("/api/incidents/{incident_id}/analyze")
def analyze_incident(incident_id: int, db: Session = Depends(get_db)):
    incident = db.query(IncidentImage).filter_by(id=incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident image not found")
    try:
        saved, result = run_and_store_detection(incident, db)
    except Exception as exc:
        incident.processing_status = "failed"
        db.commit()
        raise HTTPException(status_code=500, detail=f"YOLO inference failed: {exc}")
    return {
        "result_id": saved.id,
        "incident_id": incident.id,
        "mission_code": incident.mission_code,
        "model": saved.model_name,
        "detection_count": saved.detection_count,
        "detections": saved.detections,
        "annotated_image_url": f"/uploads/{result['annotated_relative_path'].replace('uploads/', '')}",
        "confidence_threshold": saved.confidence_threshold,
        "warning": "Experimental object detections only. Human verification is required.",
    }


@app.get("/api/incidents/{incident_id}/analysis")
def get_incident_analysis(incident_id: int, db: Session = Depends(get_db)):
    saved = db.query(DetectionResult).filter_by(incident_id=incident_id).order_by(DetectionResult.id.desc()).first()
    if not saved:
        raise HTTPException(status_code=404, detail="No analysis result found for this image")
    annotated_url = None
    if saved.annotated_path:
        annotated_url = "/" + saved.annotated_path.replace("\\", "/")
    return {
        "result_id": saved.id,
        "incident_id": saved.incident_id,
        "mission_code": saved.mission_code,
        "model": saved.model_name,
        "detection_count": saved.detection_count,
        "detections": saved.detections,
        "annotated_image_url": annotated_url,
        "confidence_threshold": saved.confidence_threshold,
        "created_at": saved.created_at,
        "warning": "Experimental object detections only. Human verification is required.",
    }


@app.get("/api/incidents")
def list_incident_images(mission_code: str | None = None, db: Session = Depends(get_db)):
    query = db.query(IncidentImage).order_by(desc(IncidentImage.id))
    if mission_code:
        query = query.filter_by(mission_code=mission_code)
    rows = query.all()
    return [{
        "id": row.id,
        "mission_code": row.mission_code,
        "filename": row.filename,
        "image_url": f"/uploads/{Path(row.stored_path).name}",
        "latitude": row.latitude,
        "longitude": row.longitude,
        "description": row.description,
        "processing_status": row.processing_status,
        "uploaded_at": row.uploaded_at,
    } for row in rows]


@app.get("/api/detections")
def list_detections(mission_code: str | None = None, db: Session = Depends(get_db)):
    query = db.query(DetectionResult).order_by(desc(DetectionResult.id))
    if mission_code:
        query = query.filter_by(mission_code=mission_code)
    rows = query.all()
    return [{
        "id": row.id,
        "incident_id": row.incident_id,
        "mission_code": row.mission_code,
        "model": row.model_name,
        "detection_count": row.detection_count,
        "detections": row.detections,
        "annotated_image_url": "/" + row.annotated_path.replace("\\", "/") if row.annotated_path else None,
        "confidence_threshold": row.confidence_threshold,
        "created_at": row.created_at,
    } for row in rows]
