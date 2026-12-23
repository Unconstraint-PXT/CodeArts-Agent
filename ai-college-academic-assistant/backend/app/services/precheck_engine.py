from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from ..repositories import certificate_repo, declaration_repo, rule_repo
from ..models.certificate import CertificateMaterial
from ..schemas.precheck import CheckDetail, PrecheckItemResult
from ..common.logger import logger
from .compliance_service import check_duplicate, check_compliance


async def run_precheck(db: AsyncSession, declaration_ids: list[str]) -> list[PrecheckItemResult]:
    results = []
    for decl_id in declaration_ids:
        try:
            result = await _precheck_single(db, decl_id)
            results.append(result)
        except Exception as e:
            logger.warning("precheck_single_failed", decl_id=decl_id, error=str(e))
            results.append(PrecheckItemResult(
                declaration_id=decl_id,
                verdict="不通过",
                checks=[CheckDetail(
                    check_name="预审引擎",
                    passed=False,
                    problem=str(e),
                    suggestion="请检查材料后重新预审",
                )],
            ))
    return results


async def _precheck_single(db: AsyncSession, decl_id: str) -> PrecheckItemResult:
    decl = await declaration_repo.get_declaration_by_id(db, decl_id)
    if not decl:
        return PrecheckItemResult(
            declaration_id=decl_id,
            verdict="不通过",
            checks=[CheckDetail(check_name="信息完整性", passed=False, problem="申报不存在", suggestion="请检查申报ID")],
        )

    materials = await declaration_repo.get_declaration_materials(db, decl_id)
    checks = []

    checks.append(await _check_completeness(materials))
    checks.append(await _check_validity(db, materials))
    checks.append(await _check_rule_match(db, materials))
    checks.append(await _check_duplicates(db, materials, decl.student_no))
    checks.append(await _check_format_compliance(materials))

    has_fatal = any(not c.passed and c.check_name in ("重复证书检测", "信息完整性") for c in checks)
    has_warning = any(not c.passed and c.check_name not in ("重复证书检测", "信息完整性") for c in checks)

    if has_fatal:
        verdict = "不通过"
    elif has_warning:
        verdict = "警告"
    else:
        verdict = "通过"

    return PrecheckItemResult(declaration_id=decl_id, verdict=verdict, checks=checks)


async def _check_completeness(materials: list[CertificateMaterial]) -> CheckDetail:
    for m in materials:
        if not m.cert_name or not m.issuing_org or not m.obtain_date:
            missing = []
            if not m.cert_name: missing.append("证书名称")
            if not m.issuing_org: missing.append("颁发机构")
            if not m.obtain_date: missing.append("获得日期")
            return CheckDetail(
                check_name="信息完整性",
                passed=False,
                problem=f"材料{m.id}缺少: {', '.join(missing)}",
                suggestion="请补充完整证书信息",
            )
    return CheckDetail(check_name="信息完整性", passed=True)


async def _check_validity(db: AsyncSession, materials: list[CertificateMaterial]) -> CheckDetail:
    rules = await rule_repo.get_active_rules(db)
    for m in materials:
        for rule in rules:
            if rule.valid_months and m.obtain_date:
                try:
                    obtain = datetime.strptime(m.obtain_date, "%Y-%m-%d")
                    expiry = obtain.replace(year=obtain.year + rule.valid_months // 12)
                    if datetime.now() > expiry:
                        return CheckDetail(
                            check_name="证书有效期",
                            passed=False,
                            problem=f"证书{m.cert_name}已过期",
                            suggestion="请确认证书是否仍在有效期内",
                        )
                except (ValueError, TypeError):
                    pass
    return CheckDetail(check_name="证书有效期", passed=True)


async def _check_rule_match(db: AsyncSession, materials: list[CertificateMaterial]) -> CheckDetail:
    from .rule_service import match_rules
    for m in materials:
        if m.cert_name:
            matched = await match_rules(db, m.cert_name, m.issuing_org)
            if not matched:
                return CheckDetail(
                    check_name="规则匹配性",
                    passed=False,
                    problem=f"证书{m.cert_name}未找到对应加分规则",
                    suggestion="请联系教师确认加分规则",
                )
    return CheckDetail(check_name="规则匹配性", passed=True)


async def _check_duplicates(db: AsyncSession, materials: list[CertificateMaterial], student_no: str) -> CheckDetail:
    for m in materials:
        is_dup = await check_duplicate(db, m, student_no)
        if is_dup:
            return CheckDetail(
                check_name="重复证书检测",
                passed=False,
                problem=f"证书{m.cert_name}疑似重复提交",
                suggestion="请核实证书是否已提交过",
            )
    return CheckDetail(check_name="重复证书检测", passed=True)


async def _check_format_compliance(materials: list[CertificateMaterial]) -> CheckDetail:
    for m in materials:
        if m.duplicate_flag == "重复-无效":
            return CheckDetail(
                check_name="材料形式合规性",
                passed=False,
                problem=f"材料{m.id}标记为重复-无效",
                suggestion="请移除重复材料",
            )
        if m.ocr_status == "识别失败":
            return CheckDetail(
                check_name="材料形式合规性",
                passed=False,
                problem=f"材料{m.id}OCR识别失败",
                suggestion="请手动核实证书信息",
            )
    return CheckDetail(check_name="材料形式合规性", passed=True)