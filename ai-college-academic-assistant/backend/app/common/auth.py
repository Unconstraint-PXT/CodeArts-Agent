from datetime import datetime, timedelta, timezone
from typing import Any
from jose import jwt, JWTError
from fastapi import Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from .config import settings
from .exceptions import AuthError
from .error_codes import ErrorCode
from .database import get_db
from ..models.user import StudentUser, TeacherUser

security = HTTPBearer()

ROLE_STUDENT = "student"
ROLE_TEACHER = "teacher"
ROLE_ADMIN = "admin"


def create_token(user_id: str, role: str, extra: dict | None = None) -> str:
    payload = {
        "sub": user_id,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=settings.JWT_EXPIRE_HOURS),
        "iat": datetime.now(timezone.utc),
    }
    if extra:
        payload.update(extra)
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    except JWTError:
        raise AuthError(ErrorCode.AUTH_TOKEN_INVALID)


async def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> dict:
    payload = decode_token(credentials.credentials)
    user_id = payload["sub"]
    role = payload["role"]

    if role == ROLE_STUDENT:
        from sqlalchemy import select
        result = await db.execute(select(StudentUser).where(StudentUser.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise AuthError(ErrorCode.AUTH_TOKEN_INVALID)
        return {"role": role, "user": user, "user_id": user_id}
    elif role == ROLE_TEACHER:
        from sqlalchemy import select
        result = await db.execute(select(TeacherUser).where(TeacherUser.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise AuthError(ErrorCode.AUTH_TOKEN_INVALID)
        return {"role": role, "user": user, "user_id": user_id}
    elif role == ROLE_ADMIN:
        return {"role": role, "user": None, "user_id": user_id}
    else:
        raise AuthError(ErrorCode.AUTH_TOKEN_INVALID)


async def get_current_student(current: dict = Depends(get_current_user)) -> dict:
    if current["role"] != ROLE_STUDENT:
        raise AuthError(ErrorCode.AUTH_TOKEN_INVALID, "非学生角色")
    return current


async def get_current_teacher(current: dict = Depends(get_current_user)) -> dict:
    if current["role"] != ROLE_TEACHER:
        raise AuthError(ErrorCode.AUTH_TOKEN_INVALID, "非教师角色")
    return current


async def get_current_admin(current: dict = Depends(get_current_user)) -> dict:
    if current["role"] != ROLE_ADMIN:
        raise AuthError(ErrorCode.AUTH_TOKEN_INVALID, "非管理员角色")
    return current