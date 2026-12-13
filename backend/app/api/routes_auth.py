"""Authentication and RBAC management routes (no hardcoded credentials)."""

from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.core.database import AuditLog, User, get_db
from backend.app.core.security import (
    VALID_ROLES,
    create_access_token,
    get_current_user,
    hash_password,
    record_audit,
    require_roles,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["Security & Auth"])


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=60, pattern=r"^[a-zA-Z0-9_.-]+$")
    email: str = Field(..., min_length=5, max_length=160)
    password: str = Field(..., min_length=8, max_length=128)
    requested_role: str = Field(default="viewer")


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=60)
    password: str = Field(..., min_length=1, max_length=128)


class RoleUpdateRequest(BaseModel):
    role: str


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterRequest,
    x_bootstrap_secret: Optional[str] = Header(default=None),
    db: Session = Depends(get_db),
):
    existing = db.query(User).filter((User.username == payload.username) | (User.email == payload.email)).first()
    if existing:
        raise HTTPException(status_code=409, detail="Username or email already exists.")

    role = payload.requested_role.strip().lower()
    if role not in VALID_ROLES:
        raise HTTPException(status_code=422, detail=f"Invalid role '{role}'. Must be in {sorted(VALID_ROLES)}.")

    # Elevate above 'viewer' ONLY if explicit bootstrap secret matches env var
    assigned_role = "viewer"
    if role != "viewer":
        if settings.bootstrap_admin_secret and x_bootstrap_secret == settings.bootstrap_admin_secret:
            assigned_role = role
        else:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Privileged role registration requires valid bootstrap secret header or admin promotion.",
            )

    user = User(
        username=payload.username,
        email=payload.email,
        password_hash=hash_password(payload.password),
        role=assigned_role,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    record_audit(db, user.username, "USER_REGISTER", f"Registered role={user.role}")
    token = create_access_token(user.username, user.role)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {"id": user.id, "username": user.username, "email": user.email, "role": user.role},
    }


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == payload.username, User.is_active == True).first()  # noqa: E712
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password.")
    record_audit(db, user.username, "USER_LOGIN", f"role={user.role}")
    token = create_access_token(user.username, user.role)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {"id": user.id, "username": user.username, "email": user.email, "role": user.role},
    }


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return {"id": user.id, "username": user.username, "email": user.email, "role": user.role}


@router.patch("/users/{target_username}/role")
def update_role(
    target_username: str,
    payload: RoleUpdateRequest,
    admin: User = Depends(require_roles(["admin"])),
    db: Session = Depends(get_db),
):
    new_role = payload.role.strip().lower()
    if new_role not in VALID_ROLES:
        raise HTTPException(status_code=422, detail=f"Invalid role '{new_role}'.")
    target = db.query(User).filter(User.username == target_username).first()
    if not target:
        raise HTTPException(status_code=404, detail="Target user not found.")
    target.role = new_role
    db.commit()
    record_audit(db, admin.username, "ROLE_UPDATE", f"{target_username} -> {new_role}")
    return {"username": target.username, "role": target.role}


@router.get("/audit-logs")
def get_audit_logs(
    admin: User = Depends(require_roles(["admin", "analyst"])),
    db: Session = Depends(get_db),
):
    logs = db.query(AuditLog).order_by(AuditLog.id.desc()).limit(50).all()
    return {
        "requested_by": admin.username,
        "items": [
            {
                "id": l.id,
                "username": l.username,
                "action": l.action,
                "detail": l.detail,
                "created_at": l.created_at.isoformat(),
            }
            for l in logs
        ],
    }
