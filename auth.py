from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlmodel import Session, select
from db import get_session
from models import User, UserRole
from schemas import UserCreate, UserLogin, UserRead, Token
from auth import hash_password, verify_password, create_access_token, get_current_user, audit

router = APIRouter(prefix="/api/auth", tags=["auth"])

@router.post("/register", response_model=UserRead, status_code=201)
def register(
    payload: UserCreate,
    request: Request,
    session: Session = Depends(get_session),
    current: User = Depends(get_current_user),  # only authenticated admins can create users
):
    if current.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Apenas administradores podem criar usuários")
    existing = session.exec(select(User).where(User.email == payload.email)).first()
    if existing:
        raise HTTPException(status_code=400, detail="E-mail já cadastrado")
    user = User(
        email=payload.email.lower().strip(),
        hashed_password=hash_password(payload.password),
        full_name=payload.full_name.strip(),
        role=payload.role,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    audit(session, current, "user.create", "user", str(user.id), f"Criado usuário {user.email}", request)
    return user

@router.post("/login", response_model=Token)
def login(payload: UserLogin, request: Request, session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.email == payload.email.lower().strip())).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="E-mail ou senha incorretos")
    if not user.is_active:
        raise HTTPException(status_code=401, detail="Conta desativada")
    user.last_login = datetime.now(timezone.utc)
    session.add(user)
    session.commit()
    token = create_access_token({"sub": str(user.id), "role": user.role.value})
    audit(session, user, "auth.login", "user", str(user.id), "Login bem-sucedido", request)
    return Token(
        access_token=token,
        user=UserRead(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            role=user.role,
            is_active=user.is_active,
            created_at=user.created_at,
            last_login=user.last_login,
        ),
    )

@router.get("/me", response_model=UserRead)
def me(user: User = Depends(get_current_user)):
    return user
