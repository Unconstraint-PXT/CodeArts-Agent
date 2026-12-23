import re
import os
import hashlib
import asyncio
from typing import Optional
from PIL import Image
import pdfplumber
from ..common.logger import logger
from ..common.config import settings
from ..schemas.certificate import OcrResult


CERT_NAME_KEYWORDS = {
    "竞赛": "学科竞赛",
    "比赛": "学科竞赛",
    "奖学金": "荣誉称号",
    "荣誉": "荣誉称号",
    "称号": "荣誉称号",
    "优秀": "荣誉称号",
    "志愿": "社会实践",
    "实践": "社会实践",
    "服务": "社会实践",
    "活动": "文体活动",
    "体育": "文体活动",
    "艺术": "文体活动",
    "文艺": "文体活动",
    "证书": "其他",
    "资格": "其他",
    "等级": "其他",
}

ORG_KEYWORDS = ["教育部", "教育厅", "大学", "学院", "学会", "协会", "中心", "委员会", "政府", "团委"]

DATE_PATTERN = re.compile(r'(\d{4})\s*[-年/.]\s*(\d{1,2})\s*[-月/.]\s*(\d{1,2})')
DATE_PATTERN2 = re.compile(r'(\d{4})\s*[-年/.]\s*(\d{1,2})')
NUMBER_PATTERN = re.compile(r'(?:编号|证书编号|No\.?|编号：)\s*[:：]?\s*([A-Za-z0-9\-]+)', re.IGNORECASE)


async def simulate_ocr(file_path: str, file_format: str, original_filename: str = "") -> OcrResult:
    try:
        result = await asyncio.wait_for(
            _do_ocr(file_path, file_format, original_filename),
            timeout=settings.OCR_TIMEOUT_SECONDS,
        )
        return result
    except asyncio.TimeoutError:
        logger.warning("ocr_timeout", file_path=file_path)
        from ..common.exceptions import OcrError
        from ..common.error_codes import ErrorCode
        raise OcrError(ErrorCode.OCR_TIMEOUT)
    except Exception as e:
        logger.warning("ocr_failed", file_path=file_path, error=str(e))
        from ..common.exceptions import OcrError
        from ..common.error_codes import ErrorCode
        raise OcrError(ErrorCode.OCR_FAILED, detail=str(e))


async def _do_ocr(file_path: str, file_format: str, original_filename: str) -> OcrResult:
    text_content = ""
    image_info = {}

    if file_format.lower() in ("jpg", "jpeg", "png"):
        try:
            img = Image.open(file_path)
            image_info = {"width": img.width, "height": img.height, "mode": img.mode}
        except Exception:
            pass
        text_content = original_filename
    elif file_format.lower() == "pdf":
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages[:3]:
                    text_content += (page.extract_text() or "") + "\n"
        except Exception:
            pass
        if not text_content:
            text_content = original_filename

    all_text = text_content + " " + original_filename

    cert_name = _extract_cert_name(all_text)
    issuing_org = _extract_org(all_text)
    obtain_date = _extract_date(all_text)
    cert_number = _extract_number(all_text)

    return OcrResult(
        cert_name=cert_name,
        issuing_org=issuing_org,
        obtain_date=obtain_date,
        cert_number=cert_number,
    )


def _extract_cert_name(text: str) -> str | None:
    for keyword, category in CERT_NAME_KEYWORDS.items():
        if keyword in text:
            for segment in text.replace("_", " ").replace("-", " ").split():
                if keyword in segment:
                    return segment.strip()
            return f"{keyword}证书"
    name_base = os.path.splitext(text.strip().split()[0] if text.strip() else "")[0]
    return name_base if name_base else None


def _extract_org(text: str) -> str | None:
    for org_kw in ORG_KEYWORDS:
        for segment in text.split():
            if org_kw in segment:
                return segment.strip()
    return None


def _extract_date(text: str) -> str | None:
    match = DATE_PATTERN.search(text)
    if match:
        return f"{match.group(1)}-{int(match.group(2)):02d}-{int(match.group(3)):02d}"
    match = DATE_PATTERN2.search(text)
    if match:
        return f"{match.group(1)}-{int(match.group(2)):02d}"
    return None


def _extract_number(text: str) -> str | None:
    match = NUMBER_PATTERN.search(text)
    if match:
        return match.group(1)
    return None


def calculate_confidence(ocr_result: OcrResult) -> dict:
    confidence = {}
    confidence["cert_name"] = "高" if ocr_result.cert_name else "低"
    confidence["issuing_org"] = "高" if ocr_result.issuing_org else "低"
    confidence["obtain_date"] = "高" if ocr_result.obtain_date else "低"
    confidence["cert_number"] = "高" if ocr_result.cert_number else "低"
    return confidence


def compute_file_hash(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()