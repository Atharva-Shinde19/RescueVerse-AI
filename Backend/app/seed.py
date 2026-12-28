from sqlalchemy.orm import Session
from .models import Mission

SAMPLE_MISSIONS = [
    {"mission_code":"RV-2026-041","name":"Flood Response – Kolhapur","location":"Kolhapur, Maharashtra","team":"Alpha Rescue Unit","status":"Active","priority":"Critical","progress":68,"victims_detected":12},
    {"mission_code":"RV-2026-040","name":"Building Collapse – Pune","location":"Kondhwa, Pune","team":"Bravo Rescue Unit","status":"Active","priority":"High","progress":42,"victims_detected":5},
    {"mission_code":"RV-2026-039","name":"Landslide Assessment","location":"Mahabaleshwar, Maharashtra","team":"Charlie Rescue Unit","status":"Standby","priority":"Medium","progress":18,"victims_detected":2},
    {"mission_code":"RV-2026-038","name":"Urban Search Operation","location":"Nashik, Maharashtra","team":"Delta Rescue Unit","status":"Completed","priority":"Low","progress":100,"victims_detected":8},
]

def seed_missions(db: Session):
    if db.query(Mission).count() == 0:
        db.add_all([Mission(**item) for item in SAMPLE_MISSIONS])
        db.commit()
