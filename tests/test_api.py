from urllib import response

from fastapi.testclient import  TestClient

from src.app.main import app

client = TestClient(app)

def assert_request_id_header(response) -> None:
    assert "x-request-id" in response.headers
    assert response.headers["x-request-id"] != ""

def test_health_returns_ok_and_request_id()->None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert_request_id_header(response)

def test_version_returns_v1_and_request_id() -> None:
    response = client.get("/version")

    assert response.status_code == 200
    assert response.json() == {"version": "v1"}
    assert_request_id_header(response)

def test_extract_returns_structured_result_and_request_id()->None:
    response = client.get(
        "/extract",
        json={"test": "这是一个关于python和FastAPI的示列文档"}                        )

    assert response.status_code == 200
    assert response.json()["title"].endswith("...")
    assert "summary" in response.json()
    assert "keywords" in response.json()
    assert response.json()["language"] == "zh"
    assert response.json()["doc_type"] == "technical"
    assert response.json()["char_count"] > 0
    assert "entities" in response.json()
    assert "confidence" in response.json()
    assert response.json()["source"] == "rule_based"
    assert "explanation" in response.json()
    assert_request_id_header(response)

def test_extract_returns_structured_result_and_request_id() -> None:
    response = client.post(
        "/extract",
        json={"text": "这是一个关于 Python 和 FastAPI 的示例文档。"},
    )

    assert response.status_code == 200
    assert response.json()["title"].endswith("...")
    assert "summary" in response.json()
    assert "keywords" in response.json()
    assert response.json()["language"] == "zh"
    assert response.json()["doc_type"] == "technical"
    assert response.json()["char_count"] > 0
    assert "entities" in response.json()
    assert "confidence" in response.json()
    assert response.json()["source"] == "rule_based"
    assert "explanation" in response.json()
    assert_request_id_header(response)


def test_extract_returns_400_for_empty_text_and_request_id() -> None:
    response = client.post(
        "/extract",
        json={"text": "   "},
    )

    assert response.status_code == 400
    assert response.json() == {
        "error": {
            "code": "EMPTY_TEXT",
            "message": "text 不能为空",
            "retryable": False,
        }
    }
    assert_request_id_header(response)


def test_extract_returns_422_for_missing_text_and_request_id() -> None:
    response = client.post(
        "/extract",
        json={},
    )

    assert response.status_code == 422
    assert response.json() == {
        "error": {
            "code": "INVALID_REQUEST",
            "message": "请求体校验失败",
            "retryable": False,
        }
    }
    assert_request_id_header(response)

def build_valid_extraction_payload() -> dict:
    return {
        "result": {
            "title": "这是一个关于 Pytho...",
            "summary": "这是对输入文本的摘要",
            "keywords": ["Python", "FastAPI"],
            "language": "zh",
            "doc_type": "technical",
            "char_count": 24,
            "entities": ["Python", "FastAPI"],
            "confidence": 0.9,
            "source": "rule_based",
            "explanation": "语言判定为 zh；文档类型判定为 technical。",
        }
    }

def test_extract_returns_valid_for_complete_result_and_request_id() -> None:
    response = client.post(
        "/validate",
        json = build_valid_extraction_payload()
    )

    assert response.status_code == 200
    assert response.json() == {
        "valid": True,
        "missing_fields": [],
        "invalid_fields": [],
        "message": "结构化结果完整",
    }
    assert_request_id_header(response)


def test_validate_returns_invalid_for_missing_summary_and_request_id() -> None:
    payload = build_valid_extraction_payload()
    payload["result"].pop("summary")

    response = client.post(
        "/validate",
        json=payload,
    )

    assert response.status_code == 200
    assert response.json()["valid"] is False
    assert "summary" in response.json()["missing_fields"]
    assert_request_id_header(response)

def build_summarize_payload() -> dict:
    return {
        "result": {
            "title": "这是一个关于 Pytho...",
            "summary": "这是对输入文本的摘要",
            "keywords": ["Python", "FastAPI", "API"],
            "language": "zh",
            "doc_type": "technical",
            "char_count": 24,
            "entities": ["Python", "FastAPI"],
            "confidence": 0.9,
            "source": "rule_based",
            "explanation": "语言判定为 zh；文档类型判定为 technical。",
        }
    }


def test_summarize_returns_summary_text_and_request_id() -> None:
    response = client.post(
        "/summarize",
        json=build_summarize_payload(),
    )

    assert response.status_code == 200
    assert "summary_text" in response.json()
    assert "technical" in response.json()["summary_text"]
    assert "0.90" in response.json()["summary_text"]
    assert_request_id_header(response)


def test_summarize_returns_422_for_missing_required_field_and_request_id() -> None:
    payload = build_summarize_payload()
    payload["result"].pop("confidence")

    response = client.post(
        "/summarize",
        json=payload,
    )

    assert response.status_code == 422
    assert response.json() == {
        "error": {
            "code": "INVALID_REQUEST",
            "message": "请求体校验失败",
            "retryable": False,
        }
    }
    assert_request_id_header(response)


def test_extract_with_mock_llm_mode_returns_mock_llm_source_and_request_id() -> None:
    response = client.post(
        "/extract",
        json={
            "text": "这是一个关于 Python 和 FastAPI 的测试文本。",
            "mode": "mock_llm",
        },
    )

    assert response.status_code == 200
    assert response.json()["source"] == "mock_llm"
    assert response.json()["language"] == "zh"
    assert_request_id_header(response)