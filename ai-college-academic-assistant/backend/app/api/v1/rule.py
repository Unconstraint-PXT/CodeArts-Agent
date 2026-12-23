from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from ...common.database import get_db
from ...common.auth import get_current_admin
from ...services import rule_service
from ...schemas.rule import RuleCreateRequest, RuleInfo
from ...schemas.common import ApiResponse

router = APIRouter(prefix="/admin/rules", tags=["管理-加分规则"])


@router.get("", response_model=ApiResponse[list[RuleInfo]])
async def get_rules(
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_admin),
):
    result = await rule_service.get_all_rules(db)
    return ApiResponse(code=0, message="success", data=result)


@router.post("", response_model=ApiResponse[RuleInfo])
async def create_rule(
    req: RuleCreateRequest,
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_admin),
):
    result = await rule_service.create_rule(db, req)
    await db.commit()
    return ApiResponse(code=0, message="success", data=result)


@router.put("/{rule_id}", response_model=ApiResponse[RuleInfo])
async def update_rule(
    rule_id: str,
    req: RuleCreateRequest,
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_admin),
):
    result = await rule_service.update_rule(db, rule_id, req)
    await db.commit()
    return ApiResponse(code=0, message="success", data=result)


@router.delete("/{rule_id}", response_model=ApiResponse)
async def delete_rule(
    rule_id: str,
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_admin),
):
    await rule_service.delete_rule(db, rule_id)
    await db.commit()
    return ApiResponse(code=0, message="success")