from fastapi import APIRouter, Depends, UploadFile, File, Query
from sqlalchemy.ext.asyncio import AsyncSession
from ...common.database import get_db
from ...common.auth import get_current_student
from ...services import certificate_service
from ...schemas.certificate import (
    CertificateUploadResponse, CertificateSummary, CertificateDetail, OcrResultUpdate,
)
from ...schemas.common import ApiResponse

router = APIRouter(prefix="/student/certificates", tags=["学生-证书材料"])


@router.post("/upload", response_model=ApiResponse[CertificateUploadResponse])
async def upload_certificate(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_student),
):
    student_no = current["user"].student_no
    result = await certificate_service.upload_certificate(db, file, student_no)
    await db.commit()
    return ApiResponse(code=0, message="success", data=result)


@router.get("", response_model=ApiResponse[list[CertificateSummary]])
async def get_certificates(
    ocr_status: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_student),
):
    student_no = current["user"].student_no
    result = await certificate_service.get_certificates(db, student_no, ocr_status)
    return ApiResponse(code=0, message="success", data=result)


@router.get("/{material_id}", response_model=ApiResponse[CertificateDetail])
async def get_certificate_detail(
    material_id: str,
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_student),
):
    student_no = current["user"].student_no
    result = await certificate_service.get_certificate_detail(db, material_id, student_no)
    return ApiResponse(code=0, message="success", data=result)


@router.put("/{material_id}/ocr-result", response_model=ApiResponse[CertificateDetail])
async def update_ocr_result(
    material_id: str,
    req: OcrResultUpdate,
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_student),
):
    student_no = current["user"].student_no
    result = await certificate_service.update_ocr_result(
        db, material_id, student_no,
        req.cert_name, req.issuing_org, req.obtain_date, req.cert_number,
    )
    await db.commit()
    return ApiResponse(code=0, message="success", data=result)