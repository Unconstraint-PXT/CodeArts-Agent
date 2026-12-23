from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
import uuid
from ...common.database import get_db
from ...common.auth import get_current_teacher
from ...common.config import settings
from ...common.exceptions import PrecheckError
from ...common.error_codes import ErrorCode
from ...services import precheck_engine
from ...repositories import precheck_repo, declaration_repo
from ...schemas.precheck import PrecheckRequest, PrecheckBatchResponse, PrecheckReportDetail, PrecheckItemResult
from ...schemas.common import ApiResponse

router = APIRouter(prefix="/teacher/precheck", tags=["教师-AI预审"])


@router.post("", response_model=ApiResponse[PrecheckBatchResponse])
async def precheck(
    req: PrecheckRequest,
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_teacher),
):
    if len(req.declaration_ids) > settings.PRECHECK_MAX_BATCH:
        raise PrecheckError(ErrorCode.PRECHECK_TOO_MANY)

    results = await precheck_engine.run_precheck(db, req.declaration_ids)

    batch_id = uuid.uuid4().hex
    for r in results:
        await precheck_repo.create_report(
            db,
            batch_no=batch_id,
            declaration_id=r.declaration_id,
            verdict=r.verdict,
            check_details=[c.model_dump() for c in r.checks],
        )
    await db.commit()

    return ApiResponse(code=0, message="success", data=PrecheckBatchResponse(batch_id=batch_id, results=results))


@router.get("/{batch_id}", response_model=ApiResponse[PrecheckReportDetail])
async def get_precheck_report(
    batch_id: str,
    db: AsyncSession = Depends(get_db),
    current: dict = Depends(get_current_teacher),
):
    reports = await precheck_repo.get_reports_by_batch(db, batch_id)
    if not reports:
        raise PrecheckError(ErrorCode.PRECHECK_REPORT_NOT_FOUND)

    results = []
    for r in reports:
        from ...schemas.precheck import CheckDetail
        checks = [CheckDetail(**c) for c in r.check_details]
        results.append(PrecheckItemResult(
            declaration_id=r.declaration_id,
            verdict=r.verdict,
            checks=checks,
        ))

    return ApiResponse(code=0, message="success", data=PrecheckReportDetail(
        batch_id=batch_id,
        results=results,
        precheck_time=reports[0].precheck_time,
    ))