from pydantic import BaseModel
from typing import Optional, Literal


class RuleCreateRequest(BaseModel):
    rule_name: str
    match_cert_name: str
    match_org: Optional[str] = None
    score_value: float
    category: Literal["学科竞赛", "文体活动", "社会实践", "荣誉称号", "其他"]
    category_cap: float
    valid_months: Optional[int] = None
    status: Literal["启用", "禁用"] = "启用"


class RuleInfo(BaseModel):
    rule_id: str
    rule_name: str
    match_cert_name: str
    match_org: Optional[str] = None
    score_value: float
    category: str
    category_cap: float
    valid_months: Optional[int] = None
    status: str
    cached: bool = False