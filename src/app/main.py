from uuid import uuid4
from fastapi import FastAPI,Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from src.app.errors import AppError
from src.app.logger import get_logger
from src.app.services.extractor import extract_structured_info
from src.app.services.validator import validate_extraction_result
from src.app.services.summarizer import summary_extract_result
from src.app.services.llm_extractor import extract_with_mock_llm
from src.app.schemas import (
    ExtractRequest,
    ErrorResponse,
    ValidateRequest,
    ValidateResponse,
    ExtractResponse,
    HealthResponse,
    VersionResponse,
    SummaryRequest,
    SummaryResponse,
)

logger = get_logger(__name__)
app = FastAPI(
    title="Structured Doc Extraction API",
    version="0.1.0",
    description="A FastAPI service for structured document extraction.",
)

def get_request_id(request:Request)->str:
    return getattr(request.state,"request_id","unknown")

#@app.middleware("http")
#它会在每个请求进入路由前先执行一次：
#生成一个request_id
#存到request.state.request_id
#打一条开始日志
#等请求处理完后，把X-Request-ID写到响应头里
#再打一条结束日志
@app.middleware("http")
async def add_request_id(request: Request,call_next):
    request_id = str(uuid4())
    #request.state.request_id是吧数据挂在当前请求的对象上，后面路由函数，异常处理都能取出来
    request.state.request_id = request_id

    logger.info(
        "request started",
        extra = {
            "event":"request_started",
            "request_id":request_id,
            "method":request.method,
            "path":request.url.path,
        }
    )

    response = await call_next(request)
    #X-Request-Id是一个响应头
    #以后前端，日志平台，排查工具都可以靠这个ID把一整个请求链串起来
    response.headers["X-Request-Id"] = request_id

    logger.info(
        "request completed",
        extra = {
            "event":"request_completed",
            "request_id":request_id,
            "method":request.method,
            "path":request.url.path,
        },
    )

    return response

#只要项目里抛出 AppError，就统一走这里
@app.exception_handler(AppError)
def handle_app_error(request:Request,exc:AppError) -> JSONResponse:
    request_id = get_request_id(request)

    logger.error(
        "application error occurred",
        extra = {
            "event":"application_error",
            "request_id":request_id,
            "error_code":exc.code,
            "retryalbe": exc.retryable,
            "method":request.method,
            "path":request.url.path,
        }
    )
    return JSONResponse(
        status_code = 400,
        content = exc.to_dict(),
        headers={"X-Request-Id":request_id},
    )

# 只要请求体校验失败，就统一走这里
#比如：
# 缺 text
# text 类型不对
# 空字符串不符合 min_length
@app.exception_handler(RequestValidationError)
def handle_validation_error(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    request_id = get_request_id(request)

    logger.error(
        "request validation failed",
        extra={
            "event": "validation_error",
            "request_id": request_id,
            "error_code": "INVALID_REQUEST",
            "retryable": False,
            "method": request.method,
            "path": request.url.path,
        },
    )

    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "INVALID_REQUEST",
                "message": "请求体校验失败",
                "retryable": False,
            }
        },
        headers={"X-Request-ID": request_id},
    )


@app.get(
    "/health",
    response_model = HealthResponse,
    summary = "Health check",
    description = "Check whether the service is running normally."
)
def health(request:Request)->HealthResponse:
    request_id = get_request_id(request)

    logger.info(
        "health endpoint called",
        extra = {
            "event":"health_called",
            "request_id":request_id,
            "method":request.method,
            "path":request.url.path,
        }
    )
    return HealthResponse(status="ok")

@app.get(
    '/version',
    response_model = VersionResponse,
    summary = "Version check",
    description = "Return the current service version."
)
def version(request:Request)->VersionResponse:
    request_id = get_request_id(request)
    logger.info(
        "version endpoint called",
        extra = {
            "event":"version_called",
            "request_id":request_id,
            "method":request.method,
            "path":request.url.path,
        }
    )
    return VersionResponse(version="v1")

@app.post(
    "/extract",
    response_model=ExtractResponse,
    summary="Extract structured info from text",
    description="Receive raw text and return structured extraction results.",
    #告诉 OpenAPI 文档，这个接口除了成功返回以外，还会有 400 和 422 两种错误响应，而且它们长什么样。
    responses={
        400:{"model":ErrorResponse,"description":"业务错误"},
        422:{"model":ErrorResponse,"description":"请求体检验错误"}
    },
)
def extract(request:Request,payload:ExtractRequest) -> ExtractResponse:
    request_id = request.state.request_id

    logger.info(
        "extract endpoint called",
        extra = {
            "event":"extract_called",
            "request_id":request_id,
            "method":request.method,
            "path":request.url.path,
            "mode": payload.mode,
        },
    )

    if payload.mode == "mock_llm":
        result = extract_with_mock_llm(
            payload.text,request_id=request_id)
    else:
        result = extract_structured_info(payload.text)

    logger.info(
        "extract succeeded",
        extra = {
            "event":"extract_succeeded",
            "request_id":request_id,
            "method":request.method,
            "path":request.url.path,
            "mode": payload.mode,
        },
    )
    return result

@app.post(
    "/validate",
    response_model=ValidateResponse,
    summary="Validate structured extraction result",
    description="Check whether a structured extraction result is complete and valid.",
    responses={
        422:{"model":ErrorResponse,"description":"请求题校验错误"}
    }
)
def validate(payload:ValidateRequest) -> ValidateResponse:
    return validate_extraction_result(payload.result)

@app.post(
    "/summarize",
    response_model=SummaryResponse,
summary="Summarize structured extraction result",
    description="Generate a short natural-language summary from a structured extraction result.",
    responses={
        422: {"model": ErrorResponse, "description": "请求体校验错误"},
    },
)
def summarize(payload:SummaryRequest) -> SummaryResponse:
    return summary_extract_result(payload.result)
