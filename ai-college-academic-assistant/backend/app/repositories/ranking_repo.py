from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from ..models.ranking import RankingRecord
from datetime import datetime


async def get_rankings(db: AsyncSession, scope: str, scope_value: str, semester: str) -> list[RankingRecord]:
    result = await db.execute(
        select(RankingRecord)
        .where(RankingRecord.scope == scope, RankingRecord.scope_value == scope_value, RankingRecord.semester == semester)
        .order_by(RankingRecord.rank.asc())
    )
    return list(result.scalars().all())


async def replace_rankings(db: AsyncSession, scope: str, scope_value: str, semester: str, entries: list[dict]):
    await db.execute(
        delete(RankingRecord).where(
            RankingRecord.scope == scope,
            RankingRecord.scope_value == scope_value,
            RankingRecord.semester == semester,
        )
    )
    for entry in entries:
        db.add(RankingRecord(scope=scope, scope_value=scope_value, semester=semester, **entry))
    await db.flush()