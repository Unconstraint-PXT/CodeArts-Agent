from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from ..models.audit_log import AuditLog
from .logger import logger


async def write_audit_log(
    db: AsyncSession,
    operator: str,
    operation: str,
    target: str,
    detail: str | None = None,
):
    log_entry = AuditLog(
        operator=operator,
        operation=operation,
        target=target,
        detail=detail or "",
        operate_time=datetime.now(),
    )
    db.add(log_entry)
    await db.flush()
    logger.info("audit_log_written", operator=operator, operation=operation, target=target)