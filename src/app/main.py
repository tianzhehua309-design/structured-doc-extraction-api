import time
from uuid import uuid4
from fastapi import FastAPI,Request,File, Form, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from src.app.errors import AppError
from src.app.logger import get_logger
from src.app.services.extractor import extract_structured_info
from src.app.services.validator import validate_extraction_result
from src.app.services.summarizer import summary_extract_result
from src.app.services.llm_extractor import extract_with_mock_llm,extract_with_real_llm
from src.app.services.pdf_extractor import extract_text_from_pdf_bytes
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
# async def 的意思是：定义一个异步函数
# Request 不是你自己手动传的，是 FastAPI / Starlette 框架自动传进来的。
# call_next 可以理解成：当前中间件前半部分处理完了，现在把请求继续交给真正的路由函数。
async def add_request_id(request: Request, call_next):
    request_id = str(uuid4())
    request.state.request_id = request_id
    start_time = time.perf_counter()

    logger.info(
        "request started",
        extra={
            "event": "request_started",
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
        },
    )

    response = await call_next(request)

    duration_ms = round((time.perf_counter() - start_time) * 1000, 2)

    response.headers["X-Request-ID"] = request_id

    logger.info(
        "request completed",
        extra={
            "event": "request_completed",
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "duration_ms": duration_ms,
        },
    )

    return response

# @app.exception_handler(AppError) 只要项目运行过程中抛出了 AppError 类型的异常，就交给 handle_app_error() 统一处理。
@app.exception_handler(AppError)
def handle_app_error(request:Request,exc:AppError) -> JSONResponse:
    request_id = get_request_id(request)

    logger.error(
        "application error occurred",
        extra = {
            "event":"application_error",
            "request_id":request_id,
            "error_code":exc.code,
            "retryable": exc.retryable,
            "method":request.method,
            "path":request.url.path,
        }
    )
    return JSONResponse(
        status_code = 400,
        # exc.to_dict() 把这个 AppError 异常对象转换成一个字典 dict，方便作为 JSON 返回给前端。
        content = exc.to_dict(),
        headers={"X-Request-ID":request_id},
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
    summary="Extract structured information",
    description=(
        "Receive raw text and return structured extraction results. "
        "The endpoint supports rule-based extraction and mock LLM extraction mode."
    ),
    responses={
        400: {
            "model": ErrorResponse,
            "description": "Business error, such as empty text.",
        },
        422: {
            "model": ErrorResponse,
            "description": "Request body validation error.",
        },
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
            payload.text,
            request_id=request_id,
        )
    elif payload.mode == "llm":
        result = extract_with_real_llm(
            payload.text,
            request_id=request_id,
        )
    elif payload.mode == "rule":
        result = extract_structured_info(payload.text)
    else:
        raise AppError(
            code="INVALID_EXTRACT_MODE",
            message="mode 只支持 rule、mock_llm 或 llm",
            retryable=False,
        )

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

@app.post("/extract/pdf", response_model=ExtractResponse)
async def extract_pdf(
    request: Request,
    file: UploadFile = File(...),
    mode: str = Form("llm"),
) -> ExtractResponse:
    request_id = request.state.request_id

    filename = file.filename or ""

    if not filename.lower().endswith(".pdf"):
        raise AppError(
            code="INVALID_FILE_TYPE",
            message="只支持上传 PDF 文件",
            retryable=False,
        )

    pdf_bytes = await file.read()

    text = extract_text_from_pdf_bytes(pdf_bytes)

    logger.info(
        "pdf text extracted",
        extra={
            "event": "pdf_text_extracted",
            "request_id": request_id,
            "pdf_filename": filename,
            "char_count": len(text),
        },
    )

    # 防止 PDF 太长，先限制前 12000 个字符，避免一次性塞太多给模型
    max_chars = 3000
    if len(text) > max_chars:
        text = text[:max_chars]

    if mode == "mock_llm":
        result = extract_with_mock_llm(
            text,
            request_id=request_id,
        )
    elif mode == "llm":
        result = extract_with_real_llm(
            text,
            request_id=request_id,
        )
    elif mode == "rule":
        result = extract_structured_info(text)
    else:
        raise AppError(
            code="INVALID_EXTRACT_MODE",
            message="mode 只支持 rule、mock_llm 或 llm",
            retryable=False,
        )

    return result

@app.post(
    "/validate",
    response_model=ValidateResponse,
    summary="Validate structured extraction result",
    description=(
        "Check whether a structured extraction result is complete and valid. "
        "This endpoint returns valid=false for incomplete results instead of raising an exception."
    ),
    responses={
        422: {
            "model": ErrorResponse,
            "description": "Request body validation error.",
        },
    },
)
def validate(payload:ValidateRequest) -> ValidateResponse:
    return validate_extraction_result(payload.result)

@app.post(
    "/summarize",
    response_model=SummaryResponse,
    summary="Summarize structured extraction result",
    description=(
        "Generate a short natural-language summary from a structured extraction result."
    ),
    responses={
        422: {
            "model": ErrorResponse,
            "description": "Request body validation error.",
        },
    },
)
def summarize(payload:SummaryRequest) -> SummaryResponse:
    return summary_extract_result(payload.result)
