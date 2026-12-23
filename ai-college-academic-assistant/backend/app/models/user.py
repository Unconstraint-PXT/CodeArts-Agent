from sqlalchemy import String, Integer, Float, DateTime, Text, Boolean, ForeignKey, Index, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from ..common.database import Base
import uuid


def gen_id() -> str:
    return uuid.uuid4().hex


class StudentUser(Base):
    __tablename__ = "student_user"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_id)
    student_no: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(64))
    class_name: Mapped[str] = mapped_column(String(64), index=True)
    major: Mapped[str] = mapped_column(String(64))
    grade: Mapped[str] = mapped_column(String(16))
    password_hash: Mapped[str] = mapped_column(String(128))
    account_status: Mapped[str] = mapped_column(String(16), default="正常")
    create_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    update_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)


class TeacherUser(Base):
    __tablename__ = "teacher_user"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_id)
    teacher_no: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(64))
    role: Mapped[str] = mapped_column(String(16), default="teacher")
    password_hash: Mapped[str] = mapped_column(String(128))
    account_status: Mapped[str] = mapped_column(String(16), default="正常")
    create_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    update_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)

    responsible_classes: Mapped[list["TeacherResponsibleClass"]] = relationship(back_populates="teacher", cascade="all, delete-orphan")


class TeacherResponsibleClass(Base):
    __tablename__ = "teacher_responsible_class"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_id)
    teacher_id: Mapped[str] = mapped_column(ForeignKey("teacher_user.id"), index=True)
    class_name: Mapped[str] = mapped_column(String(64), index=True)

    teacher: Mapped["TeacherUser"] = relationship(back_populates="responsible_classes")