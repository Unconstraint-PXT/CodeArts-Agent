from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from ...common.database import get_db
from ...common.auth import get_current_teacher
from ...services import ranking_service
from ...schemas.ranking import RankingRequest, RankingResponse
from ...schemas.common import ApiResponse

router = APIRouter(prefix="/teacher/ranking", tags=["教师-排名"])


@router.post("/calculate", response_model=ApiResponse[RankingResponse])
async def calculate_ranking(
    req: RankingRequest,
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_teacher),
):
    result = await ranking_service.calculate_ranking(db, req)
    await db.commit()
    return ApiResponse(code=0, message="success", data=result)


@router.get("", response_model=ApiResponse[RankingResponse])
async def get_ranking(
    scope: str = Query(...),
    scope_value: str = Query(...),
    semester: str = Query(...),
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_teacher),
):
    result = await ranking_service.get_ranking(db, scope, scope_value, semester)
    return ApiResponse(code=0, message="success", data=result)