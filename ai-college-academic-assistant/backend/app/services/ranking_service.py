from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from ..repositories import ranking_repo, declaration_repo, user_repo
from ..models.user import StudentUser
from ..schemas.ranking import RankingRequest, RankingResponse, RankingEntry
from ..common.exceptions import RankingError
from ..common.error_codes import ErrorCode


async def calculate_ranking(db: AsyncSession, req: RankingRequest) -> RankingResponse:
    students = await _get_students_by_scope(db, req.scope, req.scope_value)
    if not students:
        return RankingResponse(
            scope=req.scope, scope_value=req.scope_value, rankings=[], calculate_time=datetime.now().isoformat()
        )

    student_scores = []
    for s in students:
        decls = await declaration_repo.get_all_declarations_by_student_nos(db, [s.student_no], req.semester)
        total = sum(d.total_score for d in decls)
        student_scores.append((s, round(total, 2)))

    student_scores.sort(key=lambda x: x[1], reverse=True)

    rankings = []
    current_rank = 0
    prev_score = None
    for i, (student, score) in enumerate(student_scores):
        if prev_score is None or score != prev_score:
            current_rank = i + 1
            prev_score = score
        rankings.append({
            "student_no": student.student_no,
            "student_name": student.name,
            "class_name": student.class_name,
            "total_score": score,
            "rank": current_rank,
        })

    await ranking_repo.replace_rankings(db, req.scope, req.scope_value, req.semester, rankings)

    return RankingResponse(
        scope=req.scope,
        scope_value=req.scope_value,
        rankings=[RankingEntry(**r) for r in rankings],
        calculate_time=datetime.now().isoformat(),
    )


async def get_ranking(db: AsyncSession, scope: str, scope_value: str, semester: str) -> RankingResponse:
    records = await ranking_repo.get_rankings(db, scope, scope_value, semester)
    if not records:
        raise RankingError(ErrorCode.RANKING_NOT_FOUND)
    return RankingResponse(
        scope=scope,
        scope_value=scope_value,
        rankings=[
            RankingEntry(
                student_no=r.student_no,
                student_name=r.student_name,
                class_name=r.class_name,
                total_score=r.total_score,
                rank=r.rank,
            )
            for r in records
        ],
        calculate_time=records[0].calculate_time.isoformat() if records else datetime.now().isoformat(),
    )


async def _get_students_by_scope(db: AsyncSession, scope: str, scope_value: str) -> list[StudentUser]:
    if scope == "班级":
        return await user_repo.get_students_by_class(db, scope_value)
    elif scope == "专业":
        return await user_repo.get_students_by_major(db, scope_value)
    elif scope == "年级":
        return await user_repo.get_students_by_grade(db, scope_value)
    return []