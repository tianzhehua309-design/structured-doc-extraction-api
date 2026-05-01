from src.app.services.validator import validate_extraction_result

def build_valid_result() -> dict:
    return {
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

def test_validate_extraction_result_returns_valid_for_complete_result()->None:
    result = validate_extraction_result(build_valid_result())

    assert result.valid is True
    assert result.missing_fields == []
    assert result.invalid_fields == []
    assert result.message == "结构化结果完整"

def test_validate_extraction_result_detects_missing_fields()->None:
    data = build_valid_result()
    data.pop("summary")
    result = validate_extraction_result(data)

    assert result.valid is False
    assert "summary" in result.missing_fields

def test_validate_extraction_result_detects_empty_keywords()->None:
    data = build_valid_result()
    data["keywords"] = []

    result = validate_extraction_result(data)
    assert result.valid is False
    assert "keywords" in result.missing_fields

def test_validate_extraction_result_detects_invalid_confidence() -> None:
    data = build_valid_result()
    data["confidence"] = 1.5

    result = validate_extraction_result(data)

    assert result.valid is False
    assert "confidence" in result.invalid_fields

def test_validate_extraction_result_detects_invalid_language() -> None:
    data = build_valid_result()
    data["language"] = "unknown"

    result = validate_extraction_result(data)

    assert result.valid is False
    assert "language" in result.invalid_fields





