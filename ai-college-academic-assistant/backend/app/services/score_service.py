from sqlalchemy.ext.asyncio import AsyncSession
from collections import defaultdict
from ..repositories import certificate_repo
from ..models.certificate import CertificateMaterial
from .rule_service import match_rules
from ..repositories import rule_repo
from ..common.exceptions import ScoreError
from ..common.error_codes import ErrorCode
from ..common.logger import logger


async def calculate_single_certificate_score(db: AsyncSession, material: CertificateMaterial) -> list[dict]:
    if not material.cert_name:
        return []

    matched_rules = await match_rules(db, material.cert_name, material.issuing_org)
    if not matched_rules:
        logger.info("no_matching_rule", cert_name=material.cert_name)
        return []

    details = []
    for rule in matched_rules:
        score = rule.get("score_value", 0)
        if score < 0:
            raise ScoreError(ErrorCode.SCORE_RULE_ERROR, "规则分值异常")
        details.append({
            "rule_id": rule["rule_id"],
            "rule_name": rule["rule_name"],
            "category": rule["category"],
            "score": score,
            "capped": False,
        })
    return details


async def apply_category_caps(db: AsyncSession, student_no: str, details: list[dict]) -> list[dict]:
    category_totals = defaultdict(float)
    category_caps = {}

    for d in details:
        category_totals[d["category"]] += d["score"]

    all_rules = await rule_repo.get_active_rules(db)
    for rule in all_rules:
        category_caps[rule.category] = rule.category_cap

    for d in details:
        cat = d["category"]
        cap = category_caps.get(cat, float("inf"))
        if category_totals[cat] > cap:
            ratio = cap / category_totals[cat] if category_totals[cat] > 0 else 0
            d["score"] = round(d["score"] * ratio, 2)
            d["capped"] = True

    return details


async def recalculate_score(db: AsyncSession, material_id: str):
    material = await certificate_repo.get_material_by_id(db, material_id)
    if not material or material.ocr_status != "识别成功":
        return

    details = await calculate_single_certificate_score(db, material)
    if details:
        all_materials = await certificate_repo.get_materials_by_student(db, material.student_no)
        all_details = []
        for m in all_materials:
            if m.ocr_status == "识别成功" and m.id != material_id:
                existing = await certificate_repo.get_score_details(db, m.id)
                for e in existing:
                    all_details.append({
                        "rule_id": e.rule_id,
                        "rule_name": e.rule_name,
                        "category": e.category,
                        "score": e.score,
                        "capped": e.capped,
                    })
        all_details.extend(details)
        details = await apply_category_caps(db, material.student_no, all_details)
        details = [d for d in details if d.get("rule_id")]

    await certificate_repo.replace_score_details(db, material_id, details)


async def calculate_student_total_score(db: AsyncSession, student_no: str, material_ids: list[str] | None = None) -> float:
    if material_ids:
        materials = []
        for mid in material_ids:
            m = await certificate_repo.get_material_by_id(db, mid)
            if m:
                materials.append(m)
    else:
        materials = await certificate_repo.get_materials_by_student(db, student_no)

    total = 0.0
    for m in materials:
        details = await certificate_repo.get_score_details(db, m.id)
        total += sum(d.score for d in details)
    return round(total, 2)