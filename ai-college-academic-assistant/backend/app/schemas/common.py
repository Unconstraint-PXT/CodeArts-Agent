from typing import Generic, TypeVar, Optional, Any
from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    code: int = 0
    message: str = "success"
    data: Optional[T] = None
    request_id: str = ""


class PageResult(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    size: int


def success(data: Any = None, message: str = "success") -> dict:
    return {"code": 0, "message": message, "data": data, "request_id": ""}


def error(code: int, message: str, detail: str | None = None) -> dict:
    return {"code": code, "message": message, "data": None, "request_id": ""}