from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field
from sqlalchemy import DateTime, Integer, String, Text, desc
from sqlalchemy.orm import Mapped, mapped_column, Session
from .database import Base, get_db

router = APIRouter(tags=["Teams and Communication"])

class Team(Base):
    __tablename__ = "rescue_teams"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    team_code: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(160))
    specialty: Mapped[str] = mapped_column(String(160))
    status: Mapped[str] = mapped_column(String(30), default="Available")
    mission_code: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    contact: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)

class ChatMessage(Base):
    __tablename__ = "team_messages"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    team_code: Mapped[str] = mapped_column(String(40), index=True)
    sender: Mapped[str] = mapped_column(String(120))
    message: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

class TeamCreate(BaseModel):
    team_code: str = Field(min_length=2, max_length=40)
    name: str = Field(min_length=2, max_length=160)
    specialty: str = Field(min_length=2, max_length=160)
    status: str = "Available"
    mission_code: Optional[str] = None
    contact: Optional[str] = None

class TeamStatus(BaseModel):
    status: str

class MessageIn(BaseModel):
    sender: str = Field(default="Operations Control", max_length=120)
    message: str = Field(min_length=1, max_length=4000)

class ConnectionManager:
    def __init__(self): self.rooms: dict[str, set[WebSocket]] = {}
    async def connect(self, team_code: str, ws: WebSocket):
        await ws.accept(); self.rooms.setdefault(team_code, set()).add(ws)
    def disconnect(self, team_code: str, ws: WebSocket):
        self.rooms.get(team_code, set()).discard(ws)
    async def broadcast(self, team_code: str, payload: dict):
        stale=[]
        for ws in list(self.rooms.get(team_code, set())):
            try: await ws.send_json(payload)
            except Exception: stale.append(ws)
        for ws in stale: self.disconnect(team_code, ws)

manager=ConnectionManager()

@router.get("/api/teams")
def list_teams(db: Session = Depends(get_db)):
    rows=db.query(Team).order_by(Team.id.desc()).all()
    return [team_dict(t) for t in rows]

def team_dict(t: Team):
    return {"id":t.id,"team_code":t.team_code,"name":t.name,"specialty":t.specialty,"status":t.status,"mission_code":t.mission_code,"contact":t.contact}

@router.post("/api/teams", status_code=201)
def create_team(payload: TeamCreate, db: Session = Depends(get_db)):
    if db.query(Team).filter_by(team_code=payload.team_code).first(): raise HTTPException(409,"Team code already exists")
    if payload.status not in {"Available","On Mission","Standby","Unavailable"}: raise HTTPException(400,"Invalid team status")
    team=Team(**payload.model_dump()); db.add(team); db.commit(); db.refresh(team); return team_dict(team)

@router.patch("/api/teams/{team_code}")
def update_team(team_code: str, payload: TeamStatus, db: Session = Depends(get_db)):
    if payload.status not in {"Available","On Mission","Standby","Unavailable"}: raise HTTPException(400,"Invalid team status")
    team=db.query(Team).filter_by(team_code=team_code).first()
    if not team: raise HTTPException(404,"Team not found")
    team.status=payload.status; db.commit(); db.refresh(team); return team_dict(team)

@router.get("/api/messages")
def list_messages(team_code: str, db: Session = Depends(get_db)):
    if not db.query(Team).filter_by(team_code=team_code).first(): raise HTTPException(404,"Team not found")
    rows=db.query(ChatMessage).filter_by(team_code=team_code).order_by(ChatMessage.id.asc()).limit(300).all()
    return [message_dict(m) for m in rows]

def message_dict(m: ChatMessage):
    return {"id":m.id,"team_code":m.team_code,"sender":m.sender,"message":m.message,"created_at":m.created_at.isoformat() if m.created_at else None}

@router.websocket("/ws/teams/{team_code}")
async def team_channel(ws: WebSocket, team_code: str):
    # Prototype channel: no authentication yet. Add identity and authorization before deployment.
    db=next(get_db())
    try:
        if not db.query(Team).filter_by(team_code=team_code).first():
            await ws.close(code=1008); return
    finally: db.close()
    await manager.connect(team_code,ws)
    try:
        while True:
            incoming=await ws.receive_json()
            try: payload=MessageIn.model_validate(incoming)
            except Exception: await ws.send_json({"error":"Invalid message payload"}); continue
            db=next(get_db())
            try:
                saved=ChatMessage(team_code=team_code,sender=payload.sender,message=payload.message)
                db.add(saved); db.commit(); db.refresh(saved); outgoing=message_dict(saved)
            finally: db.close()
            await manager.broadcast(team_code,outgoing)
    except WebSocketDisconnect:
        manager.disconnect(team_code,ws)
    finally:
        manager.disconnect(team_code,ws)
