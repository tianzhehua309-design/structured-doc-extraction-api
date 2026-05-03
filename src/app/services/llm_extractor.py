from pydantic import ValidationError

from src.app.clients.llm_client import LLMClient, MockLLMClient
from src.app.errors import AppError
from src.app.schemas import ExtractResponse
from src.app.settings import get_settings


def extract_with_mock_llm(text: str, request_id: str) -> ExtractResponse:
    client = MockLLMClient()
    data = client.extract(text, request_id=request_id)

    return ExtractResponse(**data)


def extract_with_real_llm(text: str, request_id: str) -> ExtractResponse:
    settings = get_settings()

    if settings.llm_base_url is None:
        raise AppError(
            code="LLM_NOT_CONFIGURED",
            message="LLM_BASE_URL 未配置",
            retryable=False,
        )

    if settings.llm_api_key is None:
        raise AppError(
            code="LLM_NOT_CONFIGURED",
            message="LLM_API_KEY 未配置",
            retryable=False,
        )

    client = LLMClient(
        base_url=settings.llm_base_url,
        api_key=settings.llm_api_key,
        model=settings.llm_model,
        timeout=settings.llm_timeout,
        max_retries=settings.llm_max_retries,
        backoff_seconds=settings.llm_backoff_seconds,
    )

    data = client.extract(text, request_id=request_id)

    try:
        return ExtractResponse(**data)
    except ValidationError:
        raise AppError(
            code="UPSTREAM_INVALID_RESPONSE",
            message="上游 LLM 返回字段不完整或类型不合法",
            retryable=True,
        )