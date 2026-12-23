from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime


class DeclarationGenerateRequest(BaseModel):
    material_ids: list[str]
    semester: str


class ScoreItem(BaseModel):
    rule_name: str
    category: str
    score: float


class DeclarationItem(BaseModel):
    material_id: str
    cert_name: str
    score_items: list[ScoreItem]


class StudentInfo(BaseModel):
    student_no: str
    name: str
    class_name: str
    major: str
    grade: str


class DeclarationPreview(BaseModel):
    declaration_id: str
    student_info: StudentInfo
    items: list[DeclarationItem]
    total_score: float


class DeclarationSummary(BaseModel):
    declaration_id: str
    semester: str
    status: str
    total_score: float
    submit_time: Optional[datetime] = None
    create_time: datetime


class DeclarationDetail(DeclarationSummary):
    items: list[DeclarationItem] = []
    audit_opinion: Optional[str] = None
    audit_time: Optional[datetime] = None
    audit_teacher: Optional[str] = None


class DeclarationSubmitResponse(BaseModel):
    declaration_id: str
    status: str
    submit_time: str


class DeclarationWithdrawResponse(BaseModel):
    declaration_id: str
    status: str