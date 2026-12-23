from sqlalchemy import String, Integer, Float, DateTime, Boolean, Index
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from ..common.database import Base
from .user import gen_id


class ScoreRule(Base):
    __tablename__ = "score_rule"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_id)
    rule_name: Mapped[str] = mapped_column(String(128))
    match_cert_name: Mapped[str] = mapped_column(String(256), index=True)
    match_org: Mapped[str | None] = mapped_column(String(256), nullable=True)
    score_value: Mapped[float] = mapped_column(Float)
    category: Mapped[str] = mapped_column(String(32))
    category_cap: Mapped[float] = mapped_column(Float)
    valid_months: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(16), default="启用")
    cached: Mapped[bool] = mapped_column(Boolean, default=False)

    create_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    update_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)