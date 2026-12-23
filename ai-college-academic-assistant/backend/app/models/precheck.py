from sqlalchemy import String, DateTime, ForeignKey, JSON, Index
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from ..common.database import Base
from .user import gen_id


class PrecheckReport(Base):
    __tablename__ = "precheck_report"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_id)
    batch_no: Mapped[str] = mapped_column(String(64), index=True)
    declaration_id: Mapped[str] = mapped_column(ForeignKey("declaration.id"), index=True)
    verdict: Mapped[str] = mapped_column(String(16))
    check_details: Mapped[list] = mapped_column(JSON)
    precheck_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)