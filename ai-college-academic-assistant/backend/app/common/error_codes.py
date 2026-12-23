from enum import IntEnum


class ErrorCode(IntEnum):
    SUCCESS = 0

    AUTH_INVALID_CREDENTIALS = 1001
    AUTH_ACCOUNT_DISABLED = 1002
    AUTH_TOKEN_INVALID = 1003

    FILE_FORMAT_UNSUPPORTED = 4001
    FILE_SIZE_EXCEEDED = 4002
    FILE_UPLOAD_INTERRUPTED = 4003
    FILE_DUPLICATE = 4004
    MATERIAL_NOT_FOUND = 4005
    MATERIAL_LOCKED = 4006

    OCR_FAILED = 4101
    OCR_TIMEOUT = 4102

    SCORE_RULE_ERROR = 4201

    DECL_DUPLICATE_SUBMIT = 4301
    DECL_NO_MATERIALS = 4302
    DECL_MATERIAL_NOT_SCORED = 4303
    DECL_NOT_PENDING = 4304
    DECL_NOT_FOUND = 4305

    PRECHECK_TOO_MANY = 4401
    PRECHECK_ENGINE_ERROR = 4402
    PRECHECK_REPORT_NOT_FOUND = 4403

    RANKING_TIMEOUT = 4501
    RANKING_NO_DATA = 4502
    RANKING_NOT_FOUND = 4503

    EXPORT_GEN_FAILED = 4601
    EXPORT_TOO_LARGE = 4602
    EXPORT_NO_DATA = 4603

    AUDIT_NO_PERMISSION = 4701
    AUDIT_ALREADY_PROCESSED = 4702
    AUDIT_SELF_DECLARATION = 4703
    AUDIT_OPINION_EMPTY = 4704

    RULE_PARAM_INVALID = 4801
    RULE_NOT_FOUND = 4802

    STORAGE_FULL = 5001
    DB_DECL_ERROR = 5002
    DB_AUDIT_ERROR = 5003


ERROR_HTTP_STATUS = {
    ErrorCode.SUCCESS: 200,
    ErrorCode.AUTH_INVALID_CREDENTIALS: 401,
    ErrorCode.AUTH_ACCOUNT_DISABLED: 403,
    ErrorCode.AUTH_TOKEN_INVALID: 401,
    ErrorCode.FILE_FORMAT_UNSUPPORTED: 400,
    ErrorCode.FILE_SIZE_EXCEEDED: 400,
    ErrorCode.FILE_UPLOAD_INTERRUPTED: 400,
    ErrorCode.FILE_DUPLICATE: 409,
    ErrorCode.MATERIAL_NOT_FOUND: 404,
    ErrorCode.MATERIAL_LOCKED: 409,
    ErrorCode.OCR_FAILED: 422,
    ErrorCode.OCR_TIMEOUT: 408,
    ErrorCode.SCORE_RULE_ERROR: 422,
    ErrorCode.DECL_DUPLICATE_SUBMIT: 409,
    ErrorCode.DECL_NO_MATERIALS: 400,
    ErrorCode.DECL_MATERIAL_NOT_SCORED: 422,
    ErrorCode.DECL_NOT_PENDING: 409,
    ErrorCode.DECL_NOT_FOUND: 404,
    ErrorCode.PRECHECK_TOO_MANY: 400,
    ErrorCode.PRECHECK_ENGINE_ERROR: 500,
    ErrorCode.PRECHECK_REPORT_NOT_FOUND: 404,
    ErrorCode.RANKING_TIMEOUT: 408,
    ErrorCode.RANKING_NO_DATA: 200,
    ErrorCode.RANKING_NOT_FOUND: 404,
    ErrorCode.EXPORT_GEN_FAILED: 500,
    ErrorCode.EXPORT_TOO_LARGE: 413,
    ErrorCode.EXPORT_NO_DATA: 422,
    ErrorCode.AUDIT_NO_PERMISSION: 403,
    ErrorCode.AUDIT_ALREADY_PROCESSED: 409,
    ErrorCode.AUDIT_SELF_DECLARATION: 403,
    ErrorCode.AUDIT_OPINION_EMPTY: 400,
    ErrorCode.RULE_PARAM_INVALID: 422,
    ErrorCode.RULE_NOT_FOUND: 404,
    ErrorCode.STORAGE_FULL: 500,
    ErrorCode.DB_DECL_ERROR: 500,
    ErrorCode.DB_AUDIT_ERROR: 500,
}

ERROR_MESSAGES = {
    ErrorCode.SUCCESS: "success",
    ErrorCode.AUTH_INVALID_CREDENTIALS: "账号或密码错误",
    ErrorCode.AUTH_ACCOUNT_DISABLED: "账号已禁用",
    ErrorCode.AUTH_TOKEN_INVALID: "令牌无效或已过期",
    ErrorCode.FILE_FORMAT_UNSUPPORTED: "不支持的文件格式",
    ErrorCode.FILE_SIZE_EXCEEDED: "文件大小超限",
    ErrorCode.FILE_UPLOAD_INTERRUPTED: "上传中断",
    ErrorCode.FILE_DUPLICATE: "重复文件上传",
    ErrorCode.MATERIAL_NOT_FOUND: "材料不存在",
    ErrorCode.MATERIAL_LOCKED: "材料已锁定",
    ErrorCode.OCR_FAILED: "OCR识别失败",
    ErrorCode.OCR_TIMEOUT: "OCR识别超时",
    ErrorCode.SCORE_RULE_ERROR: "加分规则异常",
    ErrorCode.DECL_DUPLICATE_SUBMIT: "重复提交申报",
    ErrorCode.DECL_NO_MATERIALS: "申报无证书材料",
    ErrorCode.DECL_MATERIAL_NOT_SCORED: "材料未完成核算",
    ErrorCode.DECL_NOT_PENDING: "仅待审核可撤回",
    ErrorCode.DECL_NOT_FOUND: "申报不存在",
    ErrorCode.PRECHECK_TOO_MANY: "预审数量超限",
    ErrorCode.PRECHECK_ENGINE_ERROR: "预审引擎异常",
    ErrorCode.PRECHECK_REPORT_NOT_FOUND: "预审报告不存在",
    ErrorCode.RANKING_TIMEOUT: "排名计算超时",
    ErrorCode.RANKING_NO_DATA: "排名范围无数据",
    ErrorCode.RANKING_NOT_FOUND: "无排名记录",
    ErrorCode.EXPORT_GEN_FAILED: "Excel生成失败",
    ErrorCode.EXPORT_TOO_LARGE: "导出数据量过大",
    ErrorCode.EXPORT_NO_DATA: "导出数据为空",
    ErrorCode.AUDIT_NO_PERMISSION: "无审核权限",
    ErrorCode.AUDIT_ALREADY_PROCESSED: "申报已被处理",
    ErrorCode.AUDIT_SELF_DECLARATION: "不能审核自己申报",
    ErrorCode.AUDIT_OPINION_EMPTY: "驳回意见为空",
    ErrorCode.RULE_PARAM_INVALID: "规则参数非法",
    ErrorCode.RULE_NOT_FOUND: "规则不存在",
    ErrorCode.STORAGE_FULL: "存储空间不足",
    ErrorCode.DB_DECL_ERROR: "申报提交数据库异常",
    ErrorCode.DB_AUDIT_ERROR: "审核数据库异常",
}