import pytest

from src.app.errors import AppError
from src.app.services import llm_extractor
from src.app.services.llm_extractor import (
    extract_with_mock_llm,
    extract_with_real_llm,
)
def test_extract_with_mock_llm_returns_extract_response() -> None:
    result = extract_with_mock_llm(
        "这是一个关于 Python 和 FastAPI 的测试文本。",
        request_id="test-request-id",
    )

    assert result.title.endswith("...")
    assert result.source == "mock_llm"
    assert result.language == "zh"

def test_extract_with_mock_llm_detects_english() -> None:
    result = extract_with_mock_llm(
        "This is a Python FastAPI test document.",
        request_id="test-request-id",
    )

    assert result.language == "en"
    assert result.source == "mock_llm"

def test_extract_with_real_llm_maps_missing_fields_to_app_error(monkeypatch) -> None:
    monkeypatch.setenv("LLM_BASE_URL", "http://fake-llm.test")
    monkeypatch.setenv("LLM_API_KEY", "test-api-key")
    monkeypatch.setenv("LLM_MODEL", "test-model")
    monkeypatch.setenv("LLM_TIMEOUT", "1.0")
    monkeypatch.setenv("LLM_MAX_RETRIES", "0")
    monkeypatch.setenv("LLM_BACKOFF_SECONDS", "0")

    def fake_extract(self, text: str, request_id: str | None = None):
        return {
            "title": "字段不完整",
            "summary": "缺少很多字段",
        }

    monkeypatch.setattr(llm_extractor.LLMClient, "extract", fake_extract)

    with pytest.raises(AppError) as exc_info:
        extract_with_real_llm(
            "这是一个关于 Python 和 FastAPI 的测试文本。",
            request_id="test-request-id",
        )

    assert exc_info.value.code == "UPSTREAM_INVALID_RESPONSE"
    assert exc_info.value.retryable is True