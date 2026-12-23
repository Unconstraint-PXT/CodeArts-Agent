import os
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import UploadFile
from ..repositories import certificate_repo
from ..common.config import settings
from ..common.exceptions import FileError, OcrError
from ..common.error_codes import ErrorCode
from ..common.file_storage import generate_file_path, save_file
from ..common.logger import logger
from .ocr_engine import simulate_ocr, calculate_confidence, compute_file_hash
from ..schemas.certificate import CertificateUploadResponse, OcrResult, CertificateSummary, CertificateDetail, ScoreItemSchema


async def upload_certificate(db: AsyncSession, file: UploadFile, student_no: str) -> CertificateUploadResponse:
    filename = file.filename or "unknown"
    ext = os.path.splitext(filename)[1].lstrip(".").lower()
    if ext not in settings.FILE_ALLOWED_FORMATS:
        raise FileError(ErrorCode.FILE_FORMAT_UNSUPPORTED)

    content = await file.read()
    file_size = len(content)
    if file_size > settings.FILE_MAX_SIZE_MB * 1024 * 1024:
        raise FileError(ErrorCode.FILE_SIZE_EXCEEDED)

    file_hash = compute_file_hash(content)
    is_dup = await certificate_repo.check_duplicate_hash(
        db, student_no, file_hash, settings.DUPLICATE_UPLOAD_WINDOW_SECONDS
    )
    if is_dup:
        raise FileError(ErrorCode.FILE_DUPLICATE)

    file_path = generate_file_path(student_no, filename)
    save_file(file_path, content)

    material = await certificate_repo.create_material(
        db,
        student_no=student_no,
        file_path=file_path,
        file_format=ext,
        file_size=file_size,
        file_hash=file_hash,
        ocr_status="识别中",
    )

    try:
        ocr_result = await simulate_ocr(file_path, ext, filename)
        confidence = calculate_confidence(ocr_result)
        await certificate_repo.update_ocr_result(
            db, material.id,
            ocr_result.cert_name or "",
            ocr_result.issuing_org or "",
            ocr_result.obtain_date or "",
            ocr_result.cert_number,
        )
        await certificate_repo.update_ocr_status(db, material.id, "识别成功", confidence)
        return CertificateUploadResponse(
            material_id=material.id,
            ocr_status="识别成功",
            ocr_result=ocr_result,
            confidence=confidence,
        )
    except OcrError:
        await certificate_repo.update_ocr_status(db, material.id, "识别失败")
        return CertificateUploadResponse(
            material_id=material.id,
            ocr_status="识别失败",
            ocr_result=None,
            confidence=None,
        )


async def get_certificates(db: AsyncSession, student_no: str, ocr_status: str | None = None) -> list[CertificateSummary]:
    materials = await certificate_repo.get_materials_by_student(db, student_no, ocr_status)
    return [
        CertificateSummary(
            material_id=m.id,
            file_format=m.file_format,
            file_size=m.file_size,
            upload_time=m.upload_time,
            ocr_status=m.ocr_status,
            cert_name=m.cert_name,
            issuing_org=m.issuing_org,
            obtain_date=m.obtain_date,
            cert_number=m.cert_number,
            duplicate_flag=m.duplicate_flag,
        )
        for m in materials
    ]


async def get_certificate_detail(db: AsyncSession, material_id: str, student_no: str) -> CertificateDetail:
    material = await certificate_repo.get_material_by_id(db, material_id)
    if not material:
        raise FileError(ErrorCode.MATERIAL_NOT_FOUND)
    if material.student_no != student_no:
        from ..common.exceptions import AuditError
        raise AuditError(ErrorCode.AUDIT_NO_PERMISSION)

    score_details = await certificate_repo.get_score_details(db, material_id)
    score_items = [
        ScoreItemSchema(rule_name=d.rule_name, category=d.category, score=d.score, capped=d.capped)
        for d in score_details
    ]
    total = sum(d.score for d in score_details)

    return CertificateDetail(
        material_id=material.id,
        file_format=material.file_format,
        file_size=material.file_size,
        upload_time=material.upload_time,
        ocr_status=material.ocr_status,
        cert_name=material.cert_name,
        issuing_org=material.issuing_org,
        obtain_date=material.obtain_date,
        cert_number=material.cert_number,
        duplicate_flag=material.duplicate_flag,
        confidence=material.confidence,
        score_items=score_items,
        total_score=total,
    )


async def update_ocr_result(
    db: AsyncSession, material_id: str, student_no: str,
    cert_name: str, issuing_org: str, obtain_date: str, cert_number: str | None,
) -> CertificateDetail:
    material = await certificate_repo.get_material_by_id(db, material_id)
    if not material:
        raise FileError(ErrorCode.MATERIAL_NOT_FOUND)
    if material.student_no != student_no:
        from ..common.exceptions import AuditError
        raise AuditError(ErrorCode.AUDIT_NO_PERMISSION)

    from ..repositories import declaration_repo
    decls = await declaration_repo.get_declarations_by_student(db, student_no)
    for d in decls:
        if d.status in ("待审核", "已通过", "已驳回"):
            mats = await declaration_repo.get_declaration_materials(db, d.id)
            if any(m.id == material_id for m in mats):
                raise FileError(ErrorCode.MATERIAL_LOCKED)

    await certificate_repo.update_ocr_result(db, material_id, cert_name, issuing_org, obtain_date, cert_number)

    from .score_service import recalculate_score
    await recalculate_score(db, material_id)

    return await get_certificate_detail(db, material_id, student_no)