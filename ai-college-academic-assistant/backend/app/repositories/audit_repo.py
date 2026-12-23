from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..models.audit import AuditRecord


async def create_audit_record(db: AsyncSession, **kwargs) -> AuditRecord:
    record = AuditRecord(**kwargs)
    db.add(record)
    await db.flush()
    return record


async def get_audit_by_declaration(db: AsyncSession, decl_id: str) -> AuditRecord | None:
    result = await db.execute(
        select(AuditRecord).where(AuditRecord.declaration_id == decl_id).order_by(AuditRecord.audit_time.desc())
    )
    return result.scalar_one_or_none()