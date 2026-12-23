from pydantic import BaseModel
from typing import Literal


class ReportExportRequest(BaseModel):
    scope: Literal["班级", "专业"]
    scope_values: list[str]
    semester: str