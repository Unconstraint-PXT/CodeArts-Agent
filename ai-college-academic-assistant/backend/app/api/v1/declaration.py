from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from ...common.database import get_db
from ...common.auth import get_current_student
from ...services import declaration_service
from ...schemas.declaration import (
    DeclarationGenerateRequest, DeclarationPreview, DeclarationSummary,
    DeclarationDetail, DeclarationSubmitResponse, DeclarationWithdrawResponse,
)
from ...schemas.common import ApiResponse

router = APIRouter(prefix="/student/declarations", tags=["学生-申报"])


@router.post("/generate", response_model=ApiResponse[DeclarationPreview])
async def generate_declaration(
    req: DeclarationGenerateRequest,
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_student),
):
    student_no = current["user"].student_no
    result = await declaration_service.generate_declaration(db, student_no, req)
    await db.commit()
    return ApiResponse(code=0, message="success", data=result)


@router.get("", response_model=ApiResponse[list[DeclarationSummary]])
async def get_declarations(
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_student),
):
    student_no = current["user"].student_no
    result = await declaration_service.get_declarations(db, student_no)
    return ApiResponse(code=0, message="success", data=result)


@router.get("/{declaration_id}", response_model=ApiResponse[DeclarationDetail])
async def get_declaration_detail(
    declaration_id: str,
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_student),
):
    student_no = current["user"].student_no
    result = await declaration_service.get_declaration_detail(db, declaration_id, student_no)
    return ApiResponse(code=0, message="success", data=result)


@router.post("/{declaration_id}/submit", response_model=ApiResponse[DeclarationSubmitResponse])
async def submit_declaration(
    declaration_id: str,
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_student),
):
    student_no = current["user"].student_no
    result = await declaration_service.submit_declaration(db, declaration_id, student_no)
    await db.commit()
    return ApiResponse(code=0, message="success", data=result)


@router.post("/{declaration_id}/withdraw", response_model=ApiResponse[DeclarationWithdrawResponse])
async def withdraw_declaration(
    declaration_id: str,
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_student),
):
    student_no = current["user"].student_no
    result = await declaration_service.withdraw_declaration(db, declaration_id, student_no)
    await db.commit()
    return ApiResponse(code=0, message="success", data=result)