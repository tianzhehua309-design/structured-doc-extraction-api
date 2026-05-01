from src.app.services.llm_extractor import extract_with_mock_llm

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