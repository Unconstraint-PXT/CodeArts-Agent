from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime


class CheckDetail(BaseModel):
    check_name: str
    passed: bool
    problem: Optional[str] = None
    suggestion: Optional[str] = None


class PrecheckItemResult(BaseModel):
    declaration_id: str
    verdict: Literal["通过", "警告", "不通过"]
    checks: list[CheckDetail]


class PrecheckRequest(BaseModel):
    declaration_ids: list[str]


class PrecheckBatchResponse(BaseModel):
    batch_id: str
    results: list[PrecheckItemResult]


class PrecheckReportDetail(BaseModel):
    batch_id: str
    results: list[PrecheckItemResult]
    precheck_time: datetime