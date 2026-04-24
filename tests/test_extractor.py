import pytest

from src.app.errors import AppError
from src.app.services.extractor import extract_structured_info

def test_extract_structured_info_returns_response()->None:
    text = "This is a Python FastAPI document extraction example."
    result = extract_structured_info(
        "This is a Python FastAPI document extraction example."
    )

    assert result.title.endswith("...")
    assert "摘要" in result.summary
    assert isinstance(result.keywords, list)
    assert result.language == "en"
    assert result.doc_type == "technical"
    assert result.char_count == len(text)
    assert "Python" in result.entities
    assert result.confidence > 0
    assert result.source == "rule_based"
    assert "technical" in result.explanation

def test_extract_structured_info_extracts_keywords()->None:
    result = extract_structured_info(
        "This is a Python FastAPI document extraction example."
    )

    assert "Python" in result.keywords
    assert "FastAPI" in result.keywords
    assert "API" in result.keywords

def test_extract_structured_info_returns_general_when_no_keywords_found() -> None:
    result = extract_structured_info(
        "This sentence does not match preset keywords."
    )

    assert result.keywords == ["general"]
    assert result.doc_type == "general"
    assert result.entities == []
    assert result.source == "rule_based"

def test_extract_structured_info_dectects_chinese()->None:
    result = extract_structured_info(
        "这是一个关于 Python 和 FastAPI 的示例文档。"
    )

    assert result.language == "zh"

def test_extract_structured_info_raises_error_for_empty_text() -> None:
    with pytest.raises(AppError) as exc_info:
        extract_structured_info("   ")

    assert exc_info.value.code == "EMPTY_TEXT"
    assert exc_info.value.message == "text 不能为空"
    assert exc_info.value.retryable is False