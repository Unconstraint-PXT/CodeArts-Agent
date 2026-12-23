from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
import io
from ...common.database import get_db
from ...common.auth import get_current_teacher
from ...services import report_service
from ...schemas.report import ReportExportRequest
from ...schemas.common import ApiResponse

router = APIRouter(prefix="/teacher/reports", tags=["教师-报表导出"])


@router.post("/export")
async def export_report(
    req: ReportExportRequest,
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_teacher),
):
    content, filename = await report_service.export_report(db, req)
    return StreamingResponse(
        io.BytesIO(content),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{filename}"},
    )