from sqlalchemy import String, DateTime, ForeignKey, Text, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from ..common.database import Base
from .user import gen_id


class AuditRecord(Base):
    __tablename__ = "audit_record"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_id)
    declaration_id: Mapped[str] = mapped_column(ForeignKey("declaration.id"), index=True)
    teacher_no: Mapped[str] = mapped_column(String(32))
    result: Mapped[str] = mapped_column(String(16))
    opinion: Mapped[str] = mapped_column(Text, default="")
    audit_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    precheck_report_id: Mapped[str | None] = mapped_column(String(36), nullable=True)

    declaration: Mapped["Declaration"] = relationship(back_populates="audit_records")