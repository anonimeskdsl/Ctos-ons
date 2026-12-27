from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlmodel import Session, select
from db import get_session
from models import Device, User, UserRole
from schemas import DeviceCreate, DeviceUpdate, DeviceRead
from auth import get_current_user, require_role, audit

router = APIRouter(prefix="/api/devices", tags=["devices"])

@router.get("", response_model=list[DeviceRead])
def list_devices(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    devices = session.exec(select(Device).order_by(Device.id.desc())).all()
    return devices

@router.post("", response_model=DeviceRead, status_code=201)
def create_device(
    payload: DeviceCreate,
    request: Request,
    session: Session = Depends(get_session),
    user: User = Depends(require_role(UserRole.ADMIN, UserRole.OPERATOR)),
):
    if not payload.authorization_confirmed:
        raise HTTPException(
            status_code=400,
            detail="É obrigatório confirmar que você tem autorização explícita para cadastrar este dispositivo."
        )
    device = Device(
        name=payload.name.strip(),
        platform=payload.platform,
        owner_label=payload.owner_label.strip(),
        authorization_confirmed=True,
        notes=payload.notes.strip(),
        created_by_id=user.id,
    )
    session.add(device)
    session.commit()
    session.refresh(device)
    audit(
        session, user, "device.register", "device", str(device.id),
        f"Cadastro autorizado: {device.name} ({device.platform})", request
    )
    return device

@router.get("/{device_id}", response_model=DeviceRead)
def get_device(
    device_id: int,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    device = session.get(Device, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Dispositivo não encontrado")
    return device

@router.patch("/{device_id}", response_model=DeviceRead)
def update_device(
    device_id: int,
    payload: DeviceUpdate,
    request: Request,
    session: Session = Depends(get_session),
    user: User = Depends(require_role(UserRole.ADMIN, UserRole.OPERATOR)),
):
    device = session.get(Device, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Dispositivo não encontrado")
    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(device, k, v)
    device.updated_at = datetime.now(timezone.utc)
    session.add(device)
    session.commit()
    session.refresh(device)
    audit(session, user, "device.update", "device", str(device.id), f"Atualizado: {device.name}", request)
    return device

@router.delete("/{device_id}", status_code=204)
def delete_device(
    device_id: int,
    request: Request,
    session: Session = Depends(get_session),
    user: User = Depends(require_role(UserRole.ADMIN)),
):
    device = session.get(Device, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Dispositivo não encontrado")
    name = device.name
    session.delete(device)
    session.commit()
    audit(session, user, "device.delete", "device", str(device_id), f"Removido: {name}", request)
    return None
