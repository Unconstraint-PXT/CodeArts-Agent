import os
import uuid
from datetime import datetime
from .config import settings
from .exceptions import StorageError
from .error_codes import ErrorCode
from .logger import logger


def ensure_storage_dir():
    os.makedirs(settings.FILE_STORAGE_ROOT, exist_ok=True)


def generate_file_path(student_no: str, original_filename: str) -> str:
    ext = os.path.splitext(original_filename)[1]
    date_dir = datetime.now().strftime("%Y%m%d")
    unique_name = f"{uuid.uuid4().hex}{ext}"
    dir_path = os.path.join(settings.FILE_STORAGE_ROOT, student_no, date_dir)
    os.makedirs(dir_path, exist_ok=True)
    return os.path.join(dir_path, unique_name)


def save_file(file_path: str, content: bytes):
    ensure_storage_dir()
    try:
        with open(file_path, "wb") as f:
            f.write(content)
    except OSError as e:
        logger.error("file_save_failed", error=str(e))
        raise StorageError(ErrorCode.STORAGE_FULL, detail=str(e))


def read_file(file_path: str) -> bytes:
    with open(file_path, "rb") as f:
        return f.read()


def file_exists(file_path: str) -> bool:
    return os.path.exists(file_path)


def get_file_size(file_path: str) -> int:
    return os.path.getsize(file_path)