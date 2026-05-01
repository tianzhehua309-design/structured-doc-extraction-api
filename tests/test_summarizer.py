from src.app.schemas import ExtractResponse
from src.app.services.summarizer import summary_extract_result


def build_extract_response() -> ExtractResponse:
    return ExtractResponse(
        title="这是一个关于 Pytho...",
        summary="这是对输入文本的摘要",
        keywords=["Python", "FastAPI", "API"],
        language="zh",
        doc_type="technical",
        char_count=24,
        entities=["Python", "FastAPI"],
        confidence=0.9,
        source="rule_based",
        explanation="语言判定为 zh；文档类型判定为 technical。",
    )


def test_summarize_extraction_result_returns_summary_text() -> None:
    result = summary_extract_result(build_extract_response())

    assert result.summary_text
    assert "technical" in result.summary_text
    assert "zh" in result.summary_text


def test_summarize_extraction_result_includes_confidence() -> None:
    result = summary_extract_result(build_extract_response())

    assert "0.90" in result.summary_text


def test_summarize_extraction_result_includes_keywords() -> None:
    result = summary_extract_result(build_extract_response())

    assert "Python" in result.summary_text
    assert "FastAPI" in result.summary_text