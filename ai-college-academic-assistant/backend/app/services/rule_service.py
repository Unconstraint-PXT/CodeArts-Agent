from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from ..repositories import rule_repo
from ..models.rule import ScoreRule
from ..schemas.rule import RuleCreateRequest, RuleInfo
from ..common.redis_client import cache_get, cache_set, cache_delete_pattern
from ..common.exceptions import RuleError
from ..common.error_codes import ErrorCode
from ..common.logger import logger
from ..common.config import settings


async def get_all_rules(db: AsyncSession) -> list[RuleInfo]:
    rules = await rule_repo.get_all_rules(db)
    return [_to_info(r) for r in rules]


async def create_rule(db: AsyncSession, req: RuleCreateRequest) -> RuleInfo:
    _validate_rule(req)
    rule = await rule_repo.create_rule(
        db,
        rule_name=req.rule_name,
        match_cert_name=req.match_cert_name,
        match_org=req.match_org,
        score_value=req.score_value,
        category=req.category,
        category_cap=req.category_cap,
        valid_months=req.valid_months,
        status=req.status,
    )
    await _refresh_cache(db, rule)
    return _to_info(rule)


async def update_rule(db: AsyncSession, rule_id: str, req: RuleCreateRequest) -> RuleInfo:
    _validate_rule(req)
    rule = await rule_repo.get_rule_by_id(db, rule_id)
    if not rule:
        raise RuleError(ErrorCode.RULE_NOT_FOUND)
    await rule_repo.update_rule(
        db, rule_id,
        rule_name=req.rule_name,
        match_cert_name=req.match_cert_name,
        match_org=req.match_org,
        score_value=req.score_value,
        category=req.category,
        category_cap=req.category_cap,
        valid_months=req.valid_months,
        status=req.status,
    )
    await cache_delete_pattern("rule:match:*")
    rule = await rule_repo.get_rule_by_id(db, rule_id)
    rule.cached = True
    await db.flush()
    return _to_info(rule)


async def delete_rule(db: AsyncSession, rule_id: str):
    rule = await rule_repo.get_rule_by_id(db, rule_id)
    if not rule:
        raise RuleError(ErrorCode.RULE_NOT_FOUND)
    await rule_repo.delete_rule(db, rule_id)
    await cache_delete_pattern("rule:match:*")


def _validate_rule(req: RuleCreateRequest):
    if req.score_value <= 0 or req.score_value % 0.5 != 0:
        raise RuleError(ErrorCode.RULE_PARAM_INVALID, "加分分值必须大于0且为0.5的倍数")
    if req.category_cap <= 0:
        raise RuleError(ErrorCode.RULE_PARAM_INVALID, "类别上限必须大于0")


def _to_info(rule: ScoreRule) -> RuleInfo:
    return RuleInfo(
        rule_id=rule.id,
        rule_name=rule.rule_name,
        match_cert_name=rule.match_cert_name,
        match_org=rule.match_org,
        score_value=rule.score_value,
        category=rule.category,
        category_cap=rule.category_cap,
        valid_months=rule.valid_months,
        status=rule.status,
        cached=rule.cached,
    )


async def _refresh_cache(db: AsyncSession, rule: ScoreRule):
    try:
        key = f"rule:match:{rule.match_cert_name}"
        rules = await rule_repo.get_all_rules(db, status="启用")
        matching = [r for r in rules if r.match_cert_name == rule.match_cert_name]
        await cache_set(key, [_rule_to_dict(r) for r in matching])
        rule.cached = True
        await db.flush()
    except Exception as e:
        logger.warning("cache_refresh_failed", error=str(e))
        rule.cached = False
        await db.flush()


def _rule_to_dict(rule: ScoreRule) -> dict:
    return {
        "rule_id": rule.id,
        "rule_name": rule.rule_name,
        "match_cert_name": rule.match_cert_name,
        "match_org": rule.match_org,
        "score_value": rule.score_value,
        "category": rule.category,
        "category_cap": rule.category_cap,
        "valid_months": rule.valid_months,
        "status": rule.status,
    }


async def match_rules(db: AsyncSession, cert_name: str, issuing_org: str | None = None) -> list[dict]:
    if not cert_name:
        return []

    cache_key = f"rule:match:{cert_name}"
    cached = await cache_get(cache_key)
    if cached is not None:
        matched = [r for r in cached if _matches(r, cert_name, issuing_org)]
        if matched:
            return matched
        logger.info("rule_cache_miss_fallback_db", cert_name=cert_name)

    rules = await rule_repo.get_active_rules(db)
    matched = []
    for rule in rules:
        if _matches_rule(rule, cert_name, issuing_org):
            matched.append(_rule_to_dict(rule))

    if matched:
        try:
            await cache_set(cache_key, [_rule_to_dict(r) for r in rules if r.match_cert_name == cert_name])
        except Exception as e:
            logger.warning("cache_set_failed_fallback", error=str(e))

    return matched


def _matches(rule_dict: dict, cert_name: str, issuing_org: str | None) -> bool:
    keyword = rule_dict.get("match_cert_name", "")
    if keyword and keyword not in cert_name:
        return False
    org = rule_dict.get("match_org")
    if org and issuing_org and org not in issuing_org:
        return False
    return True


def _matches_rule(rule: ScoreRule, cert_name: str, issuing_org: str | None) -> bool:
    if rule.match_cert_name and rule.match_cert_name not in cert_name:
        return False
    if rule.match_org and issuing_org and rule.match_org not in issuing_org:
        return False
    return True