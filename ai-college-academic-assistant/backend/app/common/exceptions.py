from .error_codes import ErrorCode, ERROR_HTTP_STATUS, ERROR_MESSAGES


class BizException(Exception):
    def __init__(self, code: ErrorCode, message: str | None = None, detail: str | None = None):
        self.code = code
        self.message = message or ERROR_MESSAGES.get(code, "未知错误")
        self.detail = detail
        super().__init__(self.message)

    @property
    def http_status(self) -> int:
        return ERROR_HTTP_STATUS.get(self.code, 500)


class AuthError(BizException):
    pass


class FileError(BizException):
    pass


class OcrError(BizException):
    pass


class ScoreError(BizException):
    pass


class DeclarationError(BizException):
    pass


class PrecheckError(BizException):
    pass


class RankingError(BizException):
    pass


class ReportError(BizException):
    pass


class AuditError(BizException):
    pass


class RuleError(BizException):
    pass


class StorageError(BizException):
    pass