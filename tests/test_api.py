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