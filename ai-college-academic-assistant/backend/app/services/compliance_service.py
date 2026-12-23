from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from ..repositories import certificate_repo
from ..models.certificate import CertificateMaterial
from ..common.logger import logger


async def check_duplicate(db: AsyncSession, material: CertificateMaterial, student_no: str) -> bool:
    if material.cert_number:
        normalized = material.cert_number.strip().upper()
        all_materials = await certificate_repo.get_all_materials(db)
        for m in all_materials:
            if m.id != material.id and m.cert_number:
                if m.cert_number.strip().upper() == normalized:
                    return True
    else:
        if material.cert_name and material.issuing_org and material.obtain_date:
            all_materials = await certificate_repo.get_all_materials(db)
            for m in all_materials:
                if m.id != material.id:
                    if (m.cert_name == material.cert_name and
                        m.issuing_org == material.issuing_org and
                        m.obtain_date == material.obtain_date):
                        return True
    return False


async def check_compliance(db: AsyncSession, material: CertificateMaterial) -> list[str]:
    issues = []
    if not material.cert_name or not material.issuing_org or not material.obtain_date:
        issues.append("关键信息缺失")
    if material.ocr_status == "识别失败":
        issues.append("OCR识别失败")
    if material.duplicate_flag == "重复-无效":
        issues.append("重复证书")
    return issues


async def mark_duplicates(db: AsyncSession, student_no: str):
    materials = await certificate_repo.get_materials_by_student(db, student_no)
    seen_numbers = {}
    seen_combos = {}

    for m in materials:
        if m.cert_number:
            normalized = m.cert_number.strip().upper()
            if normalized in seen_numbers:
                m.duplicate_flag = "重复-无效"
            else:
                seen_numbers[normalized] = m.id
        elif m.cert_name and m.issuing_org and m.obtain_date:
            combo = (m.cert_name, m.issuing_org, m.obtain_date)
            if combo in seen_combos:
                m.duplicate_flag = "重复-无效"
            else:
                seen_combos[combo] = m.id

    await db.flush()


async def generate_compliance_report(db: AsyncSession, materials: list[CertificateMaterial]) -> dict:
    duplicates = []
    non_compliant = []

    for m in materials:
        if m.duplicate_flag == "重复-无效":
            duplicates.append({
                "material_id": m.id,
                "cert_name": m.cert_name,
                "cert_number": m.cert_number,
            })
        issues = await check_compliance(db, m)
        if issues:
            non_compliant.append({
                "material_id": m.id,
                "cert_name": m.cert_name,
                "issues": issues,
            })

    return {"duplicates": duplicates, "non_compliant": non_compliant}