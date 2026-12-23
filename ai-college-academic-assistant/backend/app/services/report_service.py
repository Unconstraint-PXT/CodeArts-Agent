import io
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from ..repositories import declaration_repo, user_repo, ranking_repo
from ..schemas.report import ReportExportRequest
from ..schemas.ranking import RankingRequest
from ..common.exceptions import ReportError
from ..common.error_codes import ErrorCode
from ..common.config import settings
from .ranking_service import calculate_ranking


async def export_report(db: AsyncSession, req: ReportExportRequest) -> tuple[bytes, str]:
    all_rankings = []
    for scope_value in req.scope_values:
        rank_req = RankingRequest(scope=req.scope, scope_value=scope_value, semester=req.semester)
        resp = await calculate_ranking(db, rank_req)
        all_rankings.extend(resp.rankings)

    if not all_rankings:
        raise ReportError(ErrorCode.EXPORT_NO_DATA)
    if len(all_rankings) > settings.EXPORT_MAX_STUDENTS:
        raise ReportError(ErrorCode.EXPORT_TOO_LARGE)

    wb = Workbook()
    wb.remove(wb.active)

    class_groups = {}
    for r in all_rankings:
        class_groups.setdefault(r.class_name, []).append(r)

    bold_font = Font(bold=True)
    center_align = Alignment(horizontal="center", vertical="center")

    for class_name, rankings in class_groups.items():
        ws = wb.create_sheet(title=class_name[:31])
        headers = ["排名", "学号", "姓名", "班级", "综测总分"]
        ws.append(headers)
        for cell in ws[1]:
            cell.font = bold_font
            cell.alignment = center_align

        rankings.sort(key=lambda x: x.rank)
        for r in rankings:
            ws.append([r.rank, r.student_no, r.student_name, r.class_name, r.total_score])

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)

    scope_str = "_".join(req.scope_values)
    filename = f"综测排名_{scope_str}_{datetime.now().strftime('%Y%m%d')}.xlsx"

    return buf.getvalue(), filename