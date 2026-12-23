from sqlalchemy import String, Float, Integer, DateTime, Index
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from ..common.database import Base
from .user import gen_id


class RankingRecord(Base):
    __tablename__ = "ranking_record"
    __table_args__ = (
        Index("ix_ranking_scope", "scope", "scope_value", "semester"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_id)
    scope: Mapped[str] = mapped_column(String(16))
    scope_value: Mapped[str] = mapped_column(String(64))
    student_no: Mapped[str] = mapped_column(String(32), index=True)
    student_name: Mapped[str] = mapped_column(String(64))
    class_name: Mapped[str] = mapped_column(String(64))
    total_score: Mapped[float] = mapped_column(Float)
    rank: Mapped[int] = mapped_column(Integer)
    semester: Mapped[str] = mapped_column(String(32))
    calculate_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)