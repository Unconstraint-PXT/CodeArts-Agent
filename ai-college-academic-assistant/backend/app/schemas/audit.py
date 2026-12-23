from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime


class PendingDeclarationSummary(BaseModel):
    declaration_id: str
    student_no: str
    student_name: str
    class_name: str
    semester: str
    total_score: float
    submit_time: datetime


class ApproveRequest(BaseModel):
    remark: Optional[str] = None


class RejectRequest(BaseModel):
    opinion: str


class AuditResultResponse(BaseModel):
    declaration_id: str
    status: str
    audit_time: str


class BatchApproveRequest(BaseModel):
    declaration_ids: list[str]


class BatchFailItem(BaseModel):
    declaration_id: str
    reason: str


class BatchAuditResult(BaseModel):
    succeeded: list[str]
    failed: list[BatchFailItem]