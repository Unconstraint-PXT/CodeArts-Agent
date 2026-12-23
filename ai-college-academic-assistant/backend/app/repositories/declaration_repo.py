from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from datetime import datetime
from ..models.declaration import Declaration, declaration_material
from ..models.certificate import CertificateMaterial


async def create_declaration(db: AsyncSession, student_no: str, semester: str, material_ids: list[str], total_score: float) -> Declaration:
    decl = Declaration(student_no=student_no, semester=semester, total_score=total_score, status="草稿")
    db.add(decl)
    await db.flush()
    for mid in material_ids:
        await db.execute(declaration_material.insert().values(declaration_id=decl.id, material_id=mid))
    await db.flush()
    return decl


async def get_declaration_by_id(db: AsyncSession, decl_id: str) -> Declaration | None:
    result = await db.execute(select(Declaration).where(Declaration.id == decl_id))
    return result.scalar_one_or_none()


async def get_declarations_by_student(db: AsyncSession, student_no: str) -> list[Declaration]:
    result = await db.execute(
        select(Declaration).where(Declaration.student_no == student_no).order_by(Declaration.create_time.desc())
    )
    return list(result.scalars().all())


async def get_pending_declarations(db: AsyncSession, class_names: list[str]) -> list[Declaration]:
    from ..models.user import StudentUser
    result = await db.execute(
        select(Declaration)
        .join(StudentUser, Declaration.student_no == StudentUser.student_no)
        .where(Declaration.status == "待审核", StudentUser.class_name.in_(class_names))
        .order_by(Declaration.submit_time.desc())
    )
    return list(result.scalars().all())


async def get_all_declarations_by_student_nos(db: AsyncSession, student_nos: list[str], semester: str | None = None) -> list[Declaration]:
    query = select(Declaration).where(
        Declaration.student_no.in_(student_nos),
        Declaration.status == "已通过",
    )
    if semester:
        query = query.where(Declaration.semester == semester)
    result = await db.execute(query)
    return list(result.scalars().all())


async def update_declaration_status(db: AsyncSession, decl_id: str, status: str, submit_time: datetime | None = None):
    values = {"status": status}
    if submit_time:
        values["submit_time"] = submit_time
    await db.execute(update(Declaration).where(Declaration.id == decl_id).values(**values))
    await db.flush()


async def update_declaration_score(db: AsyncSession, decl_id: str, total_score: float):
    await db.execute(update(Declaration).where(Declaration.id == decl_id).values(total_score=total_score))
    await db.flush()


async def get_declaration_materials(db: AsyncSession, decl_id: str) -> list[CertificateMaterial]:
    result = await db.execute(
        select(CertificateMaterial)
        .join(declaration_material, CertificateMaterial.id == declaration_material.c.material_id)
        .where(declaration_material.c.declaration_id == decl_id)
    )
    return list(result.scalars().all())


async def replace_declaration_materials(db: AsyncSession, decl_id: str, material_ids: list[str]):
    await db.execute(declaration_material.delete().where(declaration_material.c.declaration_id == decl_id))
    for mid in material_ids:
        await db.execute(declaration_material.insert().values(declaration_id=decl_id, material_id=mid))
    await db.flush()