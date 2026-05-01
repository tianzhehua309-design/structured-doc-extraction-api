import httpx
import pytest

from src.app.clients.llm_client import MockLLMClient,LLMClient
from src.app.errors import AppError

def make_response(
    status_code: int,
    json_data=None,
    content: bytes | None = None,
) -> httpx.Response:
    request = httpx.Request("POST", "http://fake-llm.test/extract")

    if content is not None:
        return httpx.Response(
            status_code=status_code,
            content=content,
            request=request,
        )

    return httpx.Response(
        status_code=status_code,
        json=json_data,
        request=request,
    )


def test_llm_client_extract_returns_data(monkeypatch)-> None:
    def fake_post(*args,**kwargs):
        return make_response(200,json_data={
                "title": "示例标题",
                "summary": "示例摘要",
                "keywords": ["Python"],
            },)

    monkeypatch.setattr(httpx,"post",fake_post)

    client = LLMClient(base_url="http://fake-llm.test")
    result = client.extract("hello")

    assert result["title"] == "示例标题"
    assert result["keywords"] == ["Python"]

def test_llm_client_extract_passes_request_id_header(monkeypatch)->None:
    captured_headers = {}

    def fake_post(*args,**kwargs):
        captured_headers.update(kwargs.get("headers",{}))
        return make_response(200,json_data={"title":"ok"})

    monkeypatch.setattr(httpx,"post",fake_post)

    client = LLMClient(base_url="http://fake-llm.test")
    client.extract("hello",request_id="test-request-id")

    assert captured_headers["X-Request-ID"] == "test-request-id"

def test_llm_client_extract_maps_404_to_bad_request(monkeypatch) ->None:
    def fake_post(*args,**kwargs):
        return make_response(404,json_data={"error":"not found"})

    monkeypatch.setattr(httpx,"post",fake_post)

    client = LLMClient(base_url="http://fake-llm.test")

    with pytest.raises(AppError) as exc_info:
        client.extract("hello")

    assert exc_info.value.code == "UPSTREAM_BAD_REQUEST"
    assert exc_info.value.retryable is False

def test_llm_client_extract_maps_502_to_server_error(monkeypatch)->None:
    def fake_post(*args,**kwargs):
        return make_response(502,json_data={"error":"bad gateway"})

    monkeypatch.setattr(httpx,"post",fake_post)

    client = LLMClient(base_url="http://fake-llm.test")

    with pytest.raises(AppError) as exc_info:
        client.extract("hello")

    assert exc_info.value.code == "UPSTREAM_SERVER_ERROR"
    assert exc_info.value.retryable is True

def test_llm_client_extract_maps_timeout_to_app_error(monkeypatch)->None:
    def fake_post(*args,**kwargs):
        request = httpx.Request("POST", "http://fake-llm.test/extract")
        raise httpx.TimeoutException("timeout",request=request)

    monkeypatch.setattr(httpx,"post",fake_post)

    client = LLMClient(base_url="http://fake-llm.test")

    with pytest.raises(AppError) as exc_info:
        client.extract("hello")

    assert exc_info.value.code == "UPSTREAM_TIMEOUT"
    assert exc_info.value.retryable is True


def test_llm_client_extract_maps_request_error_to_app_error(monkeypatch) -> None:
    def fake_post(*args, **kwargs):
        request = httpx.Request("POST", "http://fake-llm.test/extract")
        raise httpx.RequestError("connection failed", request=request)

    monkeypatch.setattr(httpx, "post", fake_post)

    client = LLMClient(base_url="http://fake-llm.test")

    with pytest.raises(AppError) as exc_info:
        client.extract("hello")

    assert exc_info.value.code == "UPSTREAM_REQUEST_ERROR"
    assert exc_info.value.retryable is True

def test_llm_client_extract_maps_invalid_json_to_app_error(monkeypatch) -> None:
    def fake_post(*args, **kwargs):
        return make_response(200, content=b"not-json")

    monkeypatch.setattr(httpx, "post", fake_post)

    client = LLMClient(base_url="http://fake-llm.test")

    with pytest.raises(AppError) as exc_info:
        client.extract("hello")

    assert exc_info.value.code == "UPSTREAM_INVALID_JSON"
    assert exc_info.value.retryable is True

def test_llm_client_extract_rejects_non_dict_response(monkeypatch) -> None:
    def fake_post(*args, **kwargs):
        return make_response(200, json_data=["not", "a", "dict"])

    monkeypatch.setattr(httpx, "post", fake_post)

    client = LLMClient(base_url="http://fake-llm.test")

    with pytest.raises(AppError) as exc_info:
        client.extract("hello")

    assert exc_info.value.code == "UPSTREAM_INVALID_RESPONSE"
    assert exc_info.value.retryable is True

def test_Mock_llm_client_extract_return_result()->None:
    client = MockLLMClient()

    result = client.extract("这是一个关于 Python 和 FastAPI 的测试文本。")

    assert result["title"].endswith("...")
    assert result["summary"]
    assert result["language"] == "zh"
    assert result["source"] == "mock_llm"

def test_mock_llm_client_extract_detects_english() -> None:
    client = MockLLMClient()

    result = client.extract("This is a Python FastAPI test document.")

    assert result["language"] == "en"

def test_mock_llm_client_extract_raises_for_empty_text() -> None:
    client = MockLLMClient()

    with pytest.raises(AppError) as exc_info:
        client.extract("   ")

    assert exc_info.value.code == "EMPTY_TEXT"
    assert exc_info.value.retryable is False

def test_mock_llm_client_accepts_request_id() -> None:
    client = MockLLMClient()

    result = client.extract(
        "这是一个关于 Python 和 FastAPI 的测试文本。",
        request_id="test-request-id",
    )

    assert result["source"] == "mock_llm"
