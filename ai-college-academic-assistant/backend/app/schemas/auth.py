from pydantic import BaseModel
from typing import Optional, Literal


class LoginRequest(BaseModel):
    username: str
    password: str


class UserInfo(BaseModel):
    user_id: str
    role: Literal["student", "teacher", "admin"]
    name: str
    student_no: Optional[str] = None
    teacher_no: Optional[str] = None
    class_name: Optional[str] = None
    major: Optional[str] = None
    grade: Optional[str] = None
    responsible_classes: Optional[list[str]] = None


class LoginResponse(BaseModel):
    token: str
    role: Literal["student", "teacher", "admin"]
    user_info: UserInfo