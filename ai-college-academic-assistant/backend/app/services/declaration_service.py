from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from ..repositories import declaration_repo, certificate_repo, user_repo
from ..models.declaration import Declaration
from ..schemas.declaration import (
    DeclarationGenerateRequest, DeclarationPreview, DeclarationItem,
    ScoreItem, StudentInfo, DeclarationSummary, DeclarationDetail,
    DeclarationSubmitResponse, DeclarationWithdrawResponse,
)
from ..common.exceptions import DeclarationError
from ..common.error_codes import ErrorCode
from .score_service import calculate_student_total_score


async def generate_declaration(db: AsyncSession, student_no: str, req: DeclarationGenerateRequest) -> DeclarationPreview:
    if not req.material_ids:
        raise DeclarationError(ErrorCode.DECL_NO_MATERIALS)

    student = await user_repo.get_student_by_no(db, student_no)
    if not student:
        raise DeclarationError(ErrorCode.DECL_NOT_FOUND, "学生不存在")

    items = []
    total_score = 0.0
    for mid in req.material_ids:
        material = await certificate_repo.get_material_by_id(db, mid)
        if not material or material.student_no != student_no:
            raise DeclarationError(ErrorCode.DECL_MATERIAL_NOT_SCORED)
        if material.ocr_status != "识别成功":
            raise DeclarationError(ErrorCode.DECL_MATERIAL_NOT_SCORED)

        score_details = await certificate_repo.get_score_details(db, mid)
        if not score_details:
            raise DeclarationError(ErrorCode.DECL_MATERIAL_NOT_SCORED)

        score_items = [ScoreItem(rule_name=d.rule_name, category=d.category, score=d.score) for d in score_details]
        items.append(DeclarationItem(
            material_id=mid,
            cert_name=material.cert_name or "",
            score_items=score_items,
        ))
        total_score += sum(d.score for d in score_details)

    existing_decls = await declaration_repo.get_declarations_by_student(db, student_no)
    draft = None
    for d in existing_decls:
        if d.status == "草稿" and d.semester == req.semester:
            draft = d
            break

    if draft:
        await declaration_repo.replace_declaration_materials(db, draft.id, req.material_ids)
        await declaration_repo.update_declaration_score(db, draft.id, round(total_score, 2))
        decl_id = draft.id
    else:
        decl = await declaration_repo.create_declaration(db, student_no, req.semester, req.material_ids, round(total_score, 2))
        decl_id = decl.id

    student_info = StudentInfo(
        student_no=student.student_no,
        name=student.name,
        class_name=student.class_name,
        major=student.major,
        grade=student.grade,
    )

    return DeclarationPreview(
        declaration_id=decl_id,
        student_info=student_info,
        items=items,
        total_score=round(total_score, 2),
    )


async def submit_declaration(db: AsyncSession, decl_id: str, student_no: str) -> DeclarationSubmitResponse:
    decl = await declaration_repo.get_declaration_by_id(db, decl_id)
    if not decl:
        raise DeclarationError(ErrorCode.DECL_NOT_FOUND)
    if decl.student_no != student_no:
        raise DeclarationError(ErrorCode.DECL_NOT_FOUND)
    if decl.status != "草稿":
        raise DeclarationError(ErrorCode.DECL_DUPLICATE_SUBMIT)

    materials = await declaration_repo.get_declaration_materials(db, decl_id)
    if not materials:
        raise DeclarationError(ErrorCode.DECL_NO_MATERIALS)

    now = datetime.now()
    await declaration_repo.update_declaration_status(db, decl_id, "待审核", now)

    return DeclarationSubmitResponse(
        declaration_id=decl_id,
        status="待审核",
        submit_time=now.isoformat(),
    )


async def withdraw_declaration(db: AsyncSession, decl_id: str, student_no: str) -> DeclarationWithdrawResponse:
    decl = await declaration_repo.get_declaration_by_id(db, decl_id)
    if not decl:
        raise DeclarationError(ErrorCode.DECL_NOT_FOUND)
    if decl.student_no != student_no:
        raise DeclarationError(ErrorCode.DECL_NOT_FOUND)
    if decl.status != "待审核":
        raise DeclarationError(ErrorCode.DECL_NOT_PENDING)

    await declaration_repo.update_declaration_status(db, decl_id, "草稿")
    return DeclarationWithdrawResponse(declaration_id=decl_id, status="草稿")


async def get_declarations(db: AsyncSession, student_no: str) -> list[DeclarationSummary]:
    decls = await declaration_repo.get_declarations_by_student(db, student_no)
    return [
        DeclarationSummary(
            declaration_id=d.id,
            semester=d.semester,
            status=d.status,
            total_score=d.total_score,
            submit_time=d.submit_time,
            create_time=d.create_time,
        )
        for d in decls
    ]


async def get_declaration_detail(db: AsyncSession, decl_id: str, student_no: str) -> DeclarationDetail:
    decl = await declaration_repo.get_declaration_by_id(db, decl_id)
    if not decl:
        raise DeclarationError(ErrorCode.DECL_NOT_FOUND)
    if decl.student_no != student_no:
        raise DeclarationError(ErrorCode.DECL_NOT_FOUND)

    materials = await declaration_repo.get_declaration_materials(db, decl_id)
    items = []
    for m in materials:
        score_details = await certificate_repo.get_score_details(db, m.id)
        score_items = [ScoreItem(rule_name=d.rule_name, category=d.category, score=d.score) for d in score_details]
        items.append(DeclarationItem(
            material_id=m.id,
            cert_name=m.cert_name or "",
            score_items=score_items,
        ))

    from ..repositories import audit_repo
    audit = await audit_repo.get_audit_by_declaration(db, decl_id)
    audit_opinion = audit.opinion if audit else None
    audit_time = audit.audit_time if audit else None
    audit_teacher = audit.teacher_no if audit else None

    return DeclarationDetail(
        declaration_id=decl.id,
        semester=decl.semester,
        status=decl.status,
        total_score=decl.total_score,
        submit_time=decl.submit_time,
        create_time=decl.create_time,
        items=items,
        audit_opinion=audit_opinion,
        audit_time=audit_time,
        audit_teacher=audit_teacher,
    )