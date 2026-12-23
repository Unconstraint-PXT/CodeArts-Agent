import os
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from .common.database import async_session_factory
from .models.user import StudentUser, TeacherUser, TeacherResponsibleClass
from .models.rule import ScoreRule
from .services.auth_service import hash_password
from .common.logger import logger


SEED_STUDENTS = [
    {"student_no": "2026001", "name": "张三", "class_name": "计算机1班", "major": "计算机科学与技术", "grade": "2026级", "password": "123456"},
    {"student_no": "2026002", "name": "李四", "class_name": "计算机1班", "major": "计算机科学与技术", "grade": "2026级", "password": "123456"},
    {"student_no": "2026003", "name": "王五", "class_name": "计算机1班", "major": "计算机科学与技术", "grade": "2026级", "password": "123456"},
    {"student_no": "2026004", "name": "赵六", "class_name": "计算机2班", "major": "计算机科学与技术", "grade": "2026级", "password": "123456"},
    {"student_no": "2026005", "name": "孙七", "class_name": "计算机2班", "major": "计算机科学与技术", "grade": "2026级", "password": "123456"},
    {"student_no": "2026006", "name": "周八", "class_name": "软件1班", "major": "软件工程", "grade": "2026级", "password": "123456"},
    {"student_no": "2026007", "name": "吴九", "class_name": "软件1班", "major": "软件工程", "grade": "2026级", "password": "123456"},
]

SEED_TEACHERS = [
    {"teacher_no": "T001", "name": "刘老师", "classes": ["计算机1班", "计算机2班"], "password": "123456"},
    {"teacher_no": "T002", "name": "陈老师", "classes": ["软件1班"], "password": "123456"},
]

SEED_RULES = [
    {"rule_name": "国家级学科竞赛一等奖", "match_cert_name": "竞赛", "match_org": "教育部", "score_value": 5.0, "category": "学科竞赛", "category_cap": 10.0, "valid_months": 48},
    {"rule_name": "省级学科竞赛一等奖", "match_cert_name": "竞赛", "match_org": "教育厅", "score_value": 3.0, "category": "学科竞赛", "category_cap": 10.0, "valid_months": 48},
    {"rule_name": "校级奖学金", "match_cert_name": "奖学金", "match_org": None, "score_value": 2.0, "category": "荣誉称号", "category_cap": 6.0, "valid_months": None},
    {"rule_name": "优秀学生干部", "match_cert_name": "优秀", "match_org": None, "score_value": 1.5, "category": "荣誉称号", "category_cap": 6.0, "valid_months": None},
    {"rule_name": "文体活动奖", "match_cert_name": "活动", "match_org": None, "score_value": 1.0, "category": "文体活动", "category_cap": 4.0, "valid_months": 24},
    {"rule_name": "志愿服务证书", "match_cert_name": "志愿", "match_org": None, "score_value": 0.5, "category": "社会实践", "category_cap": 3.0, "valid_months": 24},
    {"rule_name": "社会实践优秀", "match_cert_name": "实践", "match_org": None, "score_value": 1.0, "category": "社会实践", "category_cap": 3.0, "valid_months": 24},
]


async def seed_data():
    async with async_session_factory() as db:
        result = await db.execute(select(StudentUser).limit(1))
        if result.scalar_one_or_none():
            return

        for s in SEED_STUDENTS:
            student = StudentUser(
                student_no=s["student_no"],
                name=s["name"],
                class_name=s["class_name"],
                major=s["major"],
                grade=s["grade"],
                password_hash=hash_password(s["password"]),
                account_status="正常",
            )
            db.add(student)

        for t in SEED_TEACHERS:
            teacher = TeacherUser(
                teacher_no=t["teacher_no"],
                name=t["name"],
                password_hash=hash_password(t["password"]),
                account_status="正常",
            )
            db.add(teacher)
            await db.flush()
            for cls in t["classes"]:
                db.add(TeacherResponsibleClass(teacher_id=teacher.id, class_name=cls))

        for r in SEED_RULES:
            rule = ScoreRule(
                rule_name=r["rule_name"],
                match_cert_name=r["match_cert_name"],
                match_org=r["match_org"],
                score_value=r["score_value"],
                category=r["category"],
                category_cap=r["category_cap"],
                valid_months=r["valid_months"],
                status="启用",
                cached=False,
            )
            db.add(rule)

        await db.commit()
        logger.info("seed_data_inserted", students=len(SEED_STUDENTS), teachers=len(SEED_TEACHERS), rules=len(SEED_RULES))