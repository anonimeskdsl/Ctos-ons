from fastapi import APIRouter, Depends
from sqlmodel import Session, select, func
from db import get_session
from models import Device, AuditEvent, User
from schemas import DashboardStats, HealthResponse
from auth import get_current_user
from config import settings

router = APIRouter(tags=["dashboard"])

@router.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(
        status="ok",
        service="ctos-one",
        version="0.2.0",
        environment=settings.environment,
    )

@router.get("/api/stats", response_model=DashboardStats)
def stats(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    total = session.exec(select(func.count(Device.id))).one()
    online = session.exec(select(func.count(Device.id)).where(Device.status == "online")).one()
    offline = session.exec(select(func.count(Device.id)).where(Device.status == "offline")).one()
    events = session.exec(select(func.count(AuditEvent.id))).one()
    users = session.exec(select(func.count(User.id)).where(User.is_active == True)).one()
    return DashboardStats(
        total_devices=total or 0,
        online_devices=online or 0,
        offline_devices=offline or 0,
        total_audit_events=events or 0,
        active_users=users or 0,
    )
