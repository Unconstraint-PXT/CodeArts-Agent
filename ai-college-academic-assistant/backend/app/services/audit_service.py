from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from ..repositories import declaration_repo, audit_repo, user_repo
from ..models.user import StudentUser
from ..schemas.audit import (
    PendingDeclarationSummary, AuditResultResponse,
    BatchApproveRequest, BatchAuditResult, BatchFailItem,
)
from ..common.exceptions import AuditError
from ..common.error_codes import ErrorCode
from ..common.audit import write_audit_log


async def get_pending_declarations(db: AsyncSession, teacher_id: str, class_name: str | None = None) -> list[PendingDeclarationSummary]:
    classes = await user_repo.get_teacher_classes(db, teacher_id)
    if class_name:
        classes = [c for c in classes if c == class_name]
    if not classes:
        return []

    decls = await declaration_repo.get_pending_declarations(db, classes)
    result = []
    for d in decls:
        student = await user_repo.get_student_by_no(db, d.student_no)
        result.append(PendingDeclarationSummary(
            declaration_id=d.id,
            student_no=d.student_no,
            student_name=student.name if student else "",
            class_name=student.class_name if student else "",
            semester=d.semester,
            total_score=d.total_score,
            submit_time=d.submit_time or datetime.now(),
        ))
    return result


async def approve_declaration(db: AsyncSession, decl_id: str, teacher_id: str, teacher_no: str, remark: str | None = None) -> AuditResultResponse:
    await _do_audit(db, decl_id, teacher_id, teacher_no, "通过", remark or "")
    return AuditResultResponse(declaration_id=decl_id, status="已通过", audit_time=datetime.now().isoformat())


async def reject_declaration(db: AsyncSession, decl_id: str, teacher_id: str, teacher_no: str, opinion: str) -> AuditResultResponse:
    if not opinion or not opinion.strip():
        raise AuditError(ErrorCode.AUDIT_OPINION_EMPTY)
    await _do_audit(db, decl_id, teacher_id, teacher_no, "驳回", opinion)
    return AuditResultResponse(declaration_id=decl_id, status="已驳回", audit_time=datetime.now().isoformat())


async def _do_audit(db: AsyncSession, decl_id: str, teacher_id: str, teacher_no: str, result: str, opinion: str):
    decl = await declaration_repo.get_declaration_by_id(db, decl_id)
    if not decl:
        raise AuditError(ErrorCode.DECL_NOT_FOUND)
    if decl.status != "待审核":
        raise AuditError(ErrorCode.AUDIT_ALREADY_PROCESSED)

    student = await user_repo.get_student_by_no(db, decl.student_no)
    if not student:
        raise AuditError(ErrorCode.AUDIT_NO_PERMISSION)

    classes = await user_repo.get_teacher_classes(db, teacher_id)
    if student.class_name not in classes:
        raise AuditError(ErrorCode.AUDIT_NO_PERMISSION)

    if decl.student_no == teacher_no:
        raise AuditError(ErrorCode.AUDIT_SELF_DECLARATION)

    await declaration_repo.update_declaration_status(db, decl_id, "已通过" if result == "通过" else "已驳回")

    await audit_repo.create_audit_record(
        db,
        declaration_id=decl_id,
        teacher_no=teacher_no,
        result=result,
        opinion=opinion,
    )

    await write_audit_log(
        db,
        operator=teacher_no,
        operation=f"审核{result}",
        target=f"申报{decl_id}",
        detail=opinion,
    )

    await db.commit()


async def batch_approve(db: AsyncSession, req: BatchApproveRequest, teacher_id: str, teacher_no: str) -> BatchAuditResult:
    succeeded = []
    failed = []
    for decl_id in req.declaration_ids:
        try:
            await approve_declaration(db, decl_id, teacher_id, teacher_no)
            succeeded.append(decl_id)
        except Exception as e:
            failed.append(BatchFailItem(declaration_id=decl_id, reason=str(e)))
    return BatchAuditResult(succeeded=succeeded, failed=failed)