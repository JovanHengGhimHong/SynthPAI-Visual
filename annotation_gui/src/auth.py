from __future__ import annotations

import hashlib
import os
from datetime import datetime, timedelta, timezone

import jwt
from flask import Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from config import load_app_env, required_env
from models import User


load_app_env()

COOKIE_NAME = "synthpai_annotation_token"
JWT_SECRET = required_env("ANNOTATION_JWT_SECRET")
JWT_ALGORITHM = "HS256"
SESSION_DAYS = 7


def hash_username(username: str) -> str:
    normalized = username.strip().lower()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def get_or_create_user(db: Session, username: str) -> User:
    username = username.strip()
    username_hash = hash_username(username)
    user = db.scalar(select(User).where(User.username_hash == username_hash))
    if user:
        return user

    user = User(username_hash=username_hash, display_name=username)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def issue_token(user: User) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user.id),
        "username_hash": user.username_hash,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(days=SESSION_DAYS)).timestamp()),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def user_from_request(db: Session, request: Request) -> User | None:
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        return None

    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = int(payload["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        return None

    user = db.get(User, user_id)
    if not user or user.username_hash != payload.get("username_hash"):
        return None
    return user
