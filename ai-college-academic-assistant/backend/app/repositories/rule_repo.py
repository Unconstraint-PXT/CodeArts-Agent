from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from ..models.rule import ScoreRule


async def get_all_rules(db: AsyncSession, status: str | None = None) -> list[ScoreRule]:
    query = select(ScoreRule)
    if status:
        query = query.where(ScoreRule.status == status)
    result = await db.execute(query)
    return list(result.scalars().all())


async def get_rule_by_id(db: AsyncSession, rule_id: str) -> ScoreRule | None:
    result = await db.execute(select(ScoreRule).where(ScoreRule.id == rule_id))
    return result.scalar_one_or_none()


async def create_rule(db: AsyncSession, **kwargs) -> ScoreRule:
    rule = ScoreRule(**kwargs)
    db.add(rule)
    await db.flush()
    return rule


async def update_rule(db: AsyncSession, rule_id: str, **kwargs):
    rule = await get_rule_by_id(db, rule_id)
    if rule:
        for k, v in kwargs.items():
            setattr(rule, k, v)
        await db.flush()


async def delete_rule(db: AsyncSession, rule_id: str):
    await db.execute(delete(ScoreRule).where(ScoreRule.id == rule_id))


async def get_active_rules(db: AsyncSession) -> list[ScoreRule]:
    return await get_all_rules(db, status="启用")