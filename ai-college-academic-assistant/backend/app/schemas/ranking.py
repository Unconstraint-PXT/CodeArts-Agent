from pydantic import BaseModel
from typing import Literal
from datetime import datetime


class RankingRequest(BaseModel):
    scope: Literal["班级", "专业", "年级"]
    scope_value: str
    semester: str


class RankingEntry(BaseModel):
    student_no: str
    student_name: str
    class_name: str
    total_score: float
    rank: int


class RankingResponse(BaseModel):
    scope: str
    scope_value: str
    rankings: list[RankingEntry]
    calculate_time: str