from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime


class OcrResult(BaseModel):
    cert_name: Optional[str] = None
    issuing_org: Optional[str] = None
    obtain_date: Optional[str] = None
    cert_number: Optional[str] = None


class CertificateUploadResponse(BaseModel):
    material_id: str
    ocr_status: Literal["待识别", "识别成功", "识别失败"]
    ocr_result: Optional[OcrResult] = None
    confidence: Optional[dict] = None


class CertificateSummary(BaseModel):
    material_id: str
    file_format: str
    file_size: int
    upload_time: datetime
    ocr_status: str
    cert_name: Optional[str] = None
    issuing_org: Optional[str] = None
    obtain_date: Optional[str] = None
    cert_number: Optional[str] = None
    duplicate_flag: str = "正常"


class ScoreItemSchema(BaseModel):
    rule_name: str
    category: str
    score: float
    capped: bool = False


class CertificateDetail(CertificateSummary):
    confidence: Optional[dict] = None
    score_items: list[ScoreItemSchema] = []
    total_score: float = 0.0


class OcrResultUpdate(BaseModel):
    cert_name: str
    issuing_org: str
    obtain_date: str
    cert_number: Optional[str] = None