from sqlalchemy import String, Integer, Float, DateTime, Text, ForeignKey, Index, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from ..common.database import Base
from .user import gen_id


class CertificateMaterial(Base):
    __tablename__ = "certificate_material"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_id)
    student_no: Mapped[str] = mapped_column(String(32), index=True)
    file_path: Mapped[str] = mapped_column(String(512))
    file_format: Mapped[str] = mapped_column(String(16))
    file_size: Mapped[int] = mapped_column(Integer)
    file_hash: Mapped[str] = mapped_column(String(64), index=True)
    upload_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    ocr_status: Mapped[str] = mapped_column(String(16), default="待识别")
    cert_name: Mapped[str | None] = mapped_column(String(256), nullable=True)
    issuing_org: Mapped[str | None] = mapped_column(String(256), nullable=True)
    obtain_date: Mapped[str | None] = mapped_column(String(16), nullable=True)
    cert_number: Mapped[str | None] = mapped_column(String(128), nullable=True)
    confidence: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    duplicate_flag: Mapped[str] = mapped_column(String(16), default="正常")

    create_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    score_details: Mapped[list["ScoreDetail"]] = relationship(back_populates="material", cascade="all, delete-orphan")


class ScoreDetail(Base):
    __tablename__ = "score_detail"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_id)
    material_id: Mapped[str] = mapped_column(ForeignKey("certificate_material.id"), index=True)
    rule_id: Mapped[str] = mapped_column(ForeignKey("score_rule.id"))
    rule_name: Mapped[str] = mapped_column(String(128))
    category: Mapped[str] = mapped_column(String(32))
    score: Mapped[float] = mapped_column(Float)
    capped: Mapped[bool] = mapped_column(default=False)

    material: Mapped["CertificateMaterial"] = relationship(back_populates="score_details")