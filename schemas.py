from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, EmailStr, Field
from models import UserRole

Platform = Literal["android", "ios", "windows", "linux", "macos", "other"]

# ---------- Auth ----------
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=2, max_length=120)
    role: UserRole = UserRole.OPERATOR

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserRead(BaseModel):
    id: int
    email: str
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime
    last_login: Optional[datetime] = None

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead

# ---------- Devices ----------
class DeviceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    platform: Platform
    owner_label: str = Field(min_length=1, max_length=120)
    authorization_confirmed: bool
    notes: str = Field(default="", max_length=1000)

class DeviceUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    platform: Optional[Platform] = None
    owner_label: Optional[str] = Field(default=None, min_length=1, max_length=120)
    notes: Optional[str] = Field(default=None, max_length=1000)
    status: Optional[Literal["online", "offline", "unknown"]] = None

class DeviceRead(BaseModel):
    id: int
    name: str
    platform: str
    owner_label: str
    authorization_confirmed: bool
    notes: str
    status: str
    created_by_id: Optional[int]
    created_at: datetime
    updated_at: datetime

# ---------- Audit ----------
class AuditEventRead(BaseModel):
    id: int
    actor_email: str
    action: str
    resource_type: str
    resource_id: str
    detail: str
    ip_address: Optional[str]
    created_at: datetime

# ---------- Health / Stats ----------
class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    environment: str

class DashboardStats(BaseModel):
    total_devices: int
    online_devices: int
    offline_devices: int
    total_audit_events: int
    active_users: int
