from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..models.user import StudentUser, TeacherUser, TeacherResponsibleClass


async def get_student_by_no(db: AsyncSession, student_no: str) -> StudentUser | None:
    result = await db.execute(select(StudentUser).where(StudentUser.student_no == student_no))
    return result.scalar_one_or_none()


async def get_student_by_id(db: AsyncSession, student_id: str) -> StudentUser | None:
    result = await db.execute(select(StudentUser).where(StudentUser.id == student_id))
    return result.scalar_one_or_none()


async def get_teacher_by_no(db: AsyncSession, teacher_no: str) -> TeacherUser | None:
    result = await db.execute(select(TeacherUser).where(TeacherUser.teacher_no == teacher_no))
    return result.scalar_one_or_none()


async def get_teacher_by_id(db: AsyncSession, teacher_id: str) -> TeacherUser | None:
    result = await db.execute(select(TeacherUser).where(TeacherUser.id == teacher_id))
    return result.scalar_one_or_none()


async def get_teacher_classes(db: AsyncSession, teacher_id: str) -> list[str]:
    result = await db.execute(
        select(TeacherResponsibleClass.class_name).where(TeacherResponsibleClass.teacher_id == teacher_id)
    )
    return [row[0] for row in result.all()]


async def get_students_by_class(db: AsyncSession, class_name: str) -> list[StudentUser]:
    result = await db.execute(select(StudentUser).where(StudentUser.class_name == class_name))
    return list(result.scalars().all())


async def get_students_by_major(db: AsyncSession, major: str) -> list[StudentUser]:
    result = await db.execute(select(StudentUser).where(StudentUser.major == major))
    return list(result.scalars().all())


async def get_students_by_grade(db: AsyncSession, grade: str) -> list[StudentUser]:
    result = await db.execute(select(StudentUser).where(StudentUser.grade == grade))
    return list(result.scalars().all())