from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from ...common.database import get_db
from ...common.auth import get_current_user, get_current_student, get_current_teacher, get_current_admin
from ...services import auth_service
from ...schemas.auth import LoginRequest, LoginResponse, UserInfo
from ...schemas.common import ApiResponse

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/login", response_model=ApiResponse[LoginResponse])
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await auth_service.login(db, req)
    return ApiResponse(code=0, message="success", data=result)


@router.get("/profile", response_model=ApiResponse[UserInfo])
async def profile(db: AsyncSession = Depends(get_db), current: dict = Depends(get_current_user)):
    result = await auth_service.get_profile(db, current)
    return ApiResponse(code=0, message="success", data=result)