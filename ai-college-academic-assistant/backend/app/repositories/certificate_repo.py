from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from datetime import datetime, timedelta
from ..models.certificate import CertificateMaterial, ScoreDetail


async def create_material(db: AsyncSession, **kwargs) -> CertificateMaterial:
    material = CertificateMaterial(**kwargs)
    db.add(material)
    await db.flush()
    return material


async def get_material_by_id(db: AsyncSession, material_id: str) -> CertificateMaterial | None:
    result = await db.execute(select(CertificateMaterial).where(CertificateMaterial.id == material_id))
    return result.scalar_one_or_none()


async def get_materials_by_student(db: AsyncSession, student_no: str, ocr_status: str | None = None) -> list[CertificateMaterial]:
    query = select(CertificateMaterial).where(CertificateMaterial.student_no == student_no)
    if ocr_status:
        query = query.where(CertificateMaterial.ocr_status == ocr_status)
    query = query.order_by(CertificateMaterial.upload_time.desc())
    result = await db.execute(query)
    return list(result.scalars().all())


async def check_duplicate_hash(db: AsyncSession, student_no: str, file_hash: str, window_seconds: int) -> bool:
    threshold = datetime.now() - timedelta(seconds=window_seconds)
    result = await db.execute(
        select(CertificateMaterial).where(
            CertificateMaterial.student_no == student_no,
            CertificateMaterial.file_hash == file_hash,
            CertificateMaterial.upload_time >= threshold,
        )
    )
    return result.scalar_one_or_none() is not None


async def update_ocr_result(db: AsyncSession, material_id: str, cert_name: str, issuing_org: str, obtain_date: str, cert_number: str | None):
    material = await get_material_by_id(db, material_id)
    if material:
        material.cert_name = cert_name
        material.issuing_org = issuing_org
        material.obtain_date = obtain_date
        material.cert_number = cert_number
        material.ocr_status = "识别成功"
        await db.flush()


async def update_ocr_status(db: AsyncSession, material_id: str, status: str, confidence: dict | None = None):
    material = await get_material_by_id(db, material_id)
    if material:
        material.ocr_status = status
        if confidence:
            material.confidence = confidence
        await db.flush()


async def get_score_details(db: AsyncSession, material_id: str) -> list[ScoreDetail]:
    result = await db.execute(select(ScoreDetail).where(ScoreDetail.material_id == material_id))
    return list(result.scalars().all())


async def replace_score_details(db: AsyncSession, material_id: str, details: list[dict]):
    await db.execute(delete(ScoreDetail).where(ScoreDetail.material_id == material_id))
    for d in details:
        db.add(ScoreDetail(material_id=material_id, **d))
    await db.flush()


async def get_all_materials(db: AsyncSession) -> list[CertificateMaterial]:
    result = await db.execute(select(CertificateMaterial))
    return list(result.scalars().all())


async def get_materials_by_student_nos(db: AsyncSession, student_nos: list[str]) -> list[CertificateMaterial]:
    result = await db.execute(select(CertificateMaterial).where(CertificateMaterial.student_no.in_(student_nos)))
    return list(result.scalars().all())