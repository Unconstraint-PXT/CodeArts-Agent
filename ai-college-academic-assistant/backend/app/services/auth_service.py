from sqlalchemy.ext.asyncio import AsyncSession
from passlib.context import CryptContext
from ..repositories import user_repo
from ..models.user import StudentUser, TeacherUser
from ..schemas.auth import LoginRequest, LoginResponse, UserInfo
from ..common.auth import create_token, ROLE_STUDENT, ROLE_TEACHER, ROLE_ADMIN
from ..common.exceptions import AuthError
from ..common.error_codes import ErrorCode
from ..common.desensitize import desensitize_name

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


async def login(db: AsyncSession, req: LoginRequest) -> LoginResponse:
    student = await user_repo.get_student_by_no(db, req.username)
    if student:
        if student.account_status != "正常":
            raise AuthError(ErrorCode.AUTH_ACCOUNT_DISABLED)
        if not verify_password(req.password, student.password_hash):
            raise AuthError(ErrorCode.AUTH_INVALID_CREDENTIALS)
        token = create_token(student.id, ROLE_STUDENT, {"student_no": student.student_no})
        user_info = UserInfo(
            user_id=student.id,
            role=ROLE_STUDENT,
            name=student.name,
            student_no=student.student_no,
            class_name=student.class_name,
            major=student.major,
            grade=student.grade,
        )
        return LoginResponse(token=token, role=ROLE_STUDENT, user_info=user_info)

    teacher = await user_repo.get_teacher_by_no(db, req.username)
    if teacher:
        if teacher.account_status != "正常":
            raise AuthError(ErrorCode.AUTH_ACCOUNT_DISABLED)
        if not verify_password(req.password, teacher.password_hash):
            raise AuthError(ErrorCode.AUTH_INVALID_CREDENTIALS)
        classes = await user_repo.get_teacher_classes(db, teacher.id)
        token = create_token(teacher.id, ROLE_TEACHER, {"teacher_no": teacher.teacher_no})
        user_info = UserInfo(
            user_id=teacher.id,
            role=ROLE_TEACHER,
            name=teacher.name,
            teacher_no=teacher.teacher_no,
            responsible_classes=classes,
        )
        return LoginResponse(token=token, role=ROLE_TEACHER, user_info=user_info)

    if req.username == "admin" and req.password == "admin123":
        token = create_token("admin", ROLE_ADMIN)
        user_info = UserInfo(user_id="admin", role=ROLE_ADMIN, name="管理员")
        return LoginResponse(token=token, role=ROLE_ADMIN, user_info=user_info)

    raise AuthError(ErrorCode.AUTH_INVALID_CREDENTIALS)


async def get_profile(db: AsyncSession, current: dict) -> UserInfo:
    role = current["role"]
    if role == ROLE_STUDENT:
        s: StudentUser = current["user"]
        return UserInfo(
            user_id=s.id, role=role, name=s.name, student_no=s.student_no,
            class_name=s.class_name, major=s.major, grade=s.grade,
        )
    elif role == ROLE_TEACHER:
        t: TeacherUser = current["user"]
        classes = await user_repo.get_teacher_classes(db, t.id)
        return UserInfo(
            user_id=t.id, role=role, name=t.name, teacher_no=t.teacher_no,
            responsible_classes=classes,
        )
    else:
        return UserInfo(user_id="admin", role=role, name="管理员")