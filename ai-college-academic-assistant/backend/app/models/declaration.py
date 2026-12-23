from sqlalchemy import String, Float, DateTime, ForeignKey, Index, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from ..common.database import Base
from .user import gen_id


declaration_material = Table(
    "declaration_material",
    Base.metadata,
    Column("declaration_id", ForeignKey("declaration.id"), primary_key=True),
    Column("material_id", ForeignKey("certificate_material.id"), primary_key=True),
)


class Declaration(Base):
    __tablename__ = "declaration"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_id)
    student_no: Mapped[str] = mapped_column(String(32), index=True)
    total_score: Mapped[float] = mapped_column(Float, default=0.0)
    status: Mapped[str] = mapped_column(String(16), default="草稿", index=True)
    submit_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    semester: Mapped[str] = mapped_column(String(32))
    create_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    update_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)

    materials: Mapped[list] = relationship("CertificateMaterial", secondary=declaration_material)
    audit_records: Mapped[list["AuditRecord"]] = relationship(back_populates="declaration")