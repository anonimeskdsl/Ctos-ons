from datetime import datetime, timezone
from typing import Optional
from sqlmodel import SQLModel, Field, Relationship
from enum import Enum

def utcnow():
    return datetime.now(timezone.utc)

class UserRole(str, Enum):
    ADMIN = "admin"
    OPERATOR = "operator"
    VIEWER = "viewer"

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True, max_length=255)
    hashed_password: str
    full_name: str = Field(max_length=120)
    role: UserRole = Field(default=UserRole.OPERATOR)
    is_active: bool = True
    created_at: datetime = Field(default_factory=utcnow)
    last_login: Optional[datetime] = None

class Device(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=120)
    platform: str = Field(max_length=40)
    owner_label: str = Field(max_length=120)
    authorization_confirmed: bool = False
    notes: str = Field(default="", max_length=1000)
    status: str = Field(default="online", max_length=20)  # online, offline, unknown
    created_by_id: Optional[int] = Field(default=None, foreign_key="user.id")
    created_at: datetime = Field(default_factory=utcnow)
    updated_at: datetime = Field(default_factory=utcnow)

class AuditEvent(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    actor_id: Optional[int] = Field(default=None, foreign_key="user.id")
    actor_email: str = Field(max_length=255)
    action: str = Field(max_length=80)
    resource_type: str = Field(max_length=40)
    resource_id: str = Field(default="", max_length=40)
    detail: str = Field(default="", max_length=1000)
    ip_address: Optional[str] = Field(default=None, max_length=45)
    created_at: datetime = Field(default_factory=utcnow)
