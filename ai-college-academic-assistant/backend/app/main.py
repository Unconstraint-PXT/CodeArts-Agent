from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uuid

from contextlib import asynccontextmanager

from .common.config import settings
from .common.database import init_db, engine
from .common.redis_client import init_redis, close_redis
from .common.logger import logger, bind_request_context
from .common.exceptions import BizException
from .common.error_codes import ErrorCode, ERROR_HTTP_STATUS, ERROR_MESSAGES
from .api.v1.auth import router as auth_router
from .api.v1.certificate import router as cert_router
from .api.v1.declaration import router as decl_router
from .api.v1.audit import router as audit_router
from .api.v1.precheck import router as precheck_router
from .api.v1.ranking import router as ranking_router
from .api.v1.report import router as report_router
from .api.v1.rule import router as rule_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await init_redis()
    from .seed import seed_data
    await seed_data()
    logger.info("app_started", version=settings.APP_VERSION)
    yield
    await close_redis()
    await engine.dispose()
    logger.info("app_stopped")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", uuid.uuid4().hex)
    bind_request_context(request_id)
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


@app.exception_handler(BizException)
async def biz_exception_handler(request: Request, exc: BizException):
    request_id = request.headers.get("X-Request-ID", "")
    logger.warning("biz_exception", code=exc.code, message=exc.message, detail=exc.detail)
    return JSONResponse(
        status_code=ERROR_HTTP_STATUS.get(exc.code, 500),
        content={
            "code": exc.code,
            "message": exc.message,
            "data": None,
            "request_id": request_id,
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    request_id = request.headers.get("X-Request-ID", "")
    logger.error("unhandled_exception", error=str(exc), exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "code": 5000,
            "message": "服务器内部错误",
            "data": None,
            "request_id": request_id,
        },
    )


prefix = "/api/v1"
app.include_router(auth_router, prefix=prefix)
app.include_router(cert_router, prefix=prefix)
app.include_router(decl_router, prefix=prefix)
app.include_router(audit_router, prefix=prefix)
app.include_router(precheck_router, prefix=prefix)
app.include_router(ranking_router, prefix=prefix)
app.include_router(report_router, prefix=prefix)
app.include_router(rule_router, prefix=prefix)


@app.get("/health")
async def health():
    return {"status": "ok", "version": settings.APP_VERSION}