from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..models.precheck import PrecheckReport


async def create_report(db: AsyncSession, **kwargs) -> PrecheckReport:
    report = PrecheckReport(**kwargs)
    db.add(report)
    await db.flush()
    return report


async def get_reports_by_batch(db: AsyncSession, batch_id: str) -> list[PrecheckReport]:
    result = await db.execute(
        select(PrecheckReport).where(PrecheckReport.batch_no == batch_id)
    )
    return list(result.scalars().all())