from __future__ import annotations

import hashlib
import hmac
import time
from datetime import datetime, timedelta, timezone
from uuid import UUID

from fastapi import Depends, Header, HTTPException
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.models import UserProfile

ALGORITHM = "HS256"


def create_token(user_id: UUID, role: str) -> str:
    settings = get_settings()
    payload = {
        "sub": str(user_id),
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(days=settings.guest_token_ttl_days),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    settings = get_settings()
    try:
        return jwt.decode(token, settings.jwt_secret, algorithms=[ALGORITHM])
    except JWTError as exc:
        raise HTTPException(status_code=401, detail="Invalid session") from exc


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> UserProfile:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Guest session required")
    payload = decode_token(authorization.split(" ", 1)[1])
    user = db.get(UserProfile, UUID(payload["sub"]))
    if not user or user.deleted_at is not None:
        raise HTTPException(status_code=401, detail="Unknown session")
    return user


def require_admin(
    x_admin_token: str | None = Header(default=None),
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> UserProfile | None:
    settings = get_settings()
    if x_admin_token and hmac.compare_digest(x_admin_token, settings.admin_bootstrap_token):
        return None
    if authorization and authorization.lower().startswith("bearer "):
        user = get_current_user(authorization, db)
        if user.role in {"admin", "editor", "reviewer", "translator"}:
            return user
    raise HTTPException(status_code=403, detail="Admin authorization required")


def hash_ip(value: str) -> str:
    settings = get_settings()
    return hashlib.sha256(f"{settings.jwt_secret}:{value}:{int(time.time() // 86400)}".encode()).hexdigest()[:32]
