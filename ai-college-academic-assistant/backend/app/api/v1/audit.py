from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from ...common.database import get_db
from ...common.auth import get_current_teacher
from ...services import audit_service, declaration_service
from ...schemas.audit import (
    PendingDeclarationSummary, ApproveRequest, RejectRequest,
    AuditResultResponse, BatchApproveRequest, BatchAuditResult,
)
from ...schemas.declaration import DeclarationDetail
from ...schemas.common import ApiResponse

router = APIRouter(prefix="/teacher/declarations", tags=["教师-审核"])


@router.get("/pending", response_model=ApiResponse[list[PendingDeclarationSummary]])
async def get_pending(
    class_name: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_teacher),
):
    teacher_id = current["user_id"]
    result = await audit_service.get_pending_declarations(db, teacher_id, class_name)
    return ApiResponse(code=0, message="success", data=result)


@router.get("/{declaration_id}", response_model=ApiResponse[DeclarationDetail])
async def get_declaration_detail(
    declaration_id: str,
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_teacher),
):
    from ...repositories import declaration_repo
    decl = await declaration_repo.get_declaration_by_id(db, declaration_id)
    if not decl:
        from ...common.exceptions import DeclarationError
        from ...common.error_codes import ErrorCode
        raise DeclarationError(ErrorCode.DECL_NOT_FOUND)
    result = await declaration_service.get_declaration_detail(db, declaration_id, decl.student_no)
    return ApiResponse(code=0, message="success", data=result)


@router.post("/{declaration_id}/approve", response_model=ApiResponse[AuditResultResponse])
async def approve(
    declaration_id: str,
    req: ApproveRequest,
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_teacher),
):
    teacher_id = current["user_id"]
    teacher_no = current["user"].teacher_no
    result = await audit_service.approve_declaration(db, declaration_id, teacher_id, teacher_no, req.remark)
    return ApiResponse(code=0, message="success", data=result)


@router.post("/{declaration_id}/reject", response_model=ApiResponse[AuditResultResponse])
async def reject(
    declaration_id: str,
    req: RejectRequest,
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_teacher),
):
    teacher_id = current["user_id"]
    teacher_no = current["user"].teacher_no
    result = await audit_service.reject_declaration(db, declaration_id, teacher_id, teacher_no, req.opinion)
    return ApiResponse(code=0, message="success", data=result)


@router.post("/batch-approve", response_model=ApiResponse[BatchAuditResult])
async def batch_approve(
    req: BatchApproveRequest,
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_teacher),
):
    teacher_id = current["user_id"]
    teacher_no = current["user"].teacher_no
    result = await audit_service.batch_approve(db, req, teacher_id, teacher_no)
    return ApiResponse(code=0, message="success", data=result)