from fastapi import APIRouter, Depends, Query
from sqlmodel import Session, select
from db import get_session
from models import AuditEvent, User, UserRole
from schemas import AuditEventRead
from auth import get_current_user, require_role

router = APIRouter(prefix="/api/audit", tags=["audit"])

@router.get("", response_model=list[AuditEventRead])
def list_audit(
    limit: int = Query(default=50, ge=1, le=200),
    session: Session = Depends(get_session),
    user: User = Depends(require_role(UserRole.ADMIN, UserRole.OPERATOR)),
):
    events = session.exec(
        select(AuditEvent).order_by(AuditEvent.id.desc()).limit(limit)
    ).all()
    return events
