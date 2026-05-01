from email import message

from src.app.schemas import ValidateResponse
# 一个合格的抽取结果必须包含这些字段。
REQUIRED_FIELDS = {
    "title",
    "summary",
    "keywords",
    "language",
    "doc_type",
    "char_count",
    "entities",
    "confidence",
    "source",
    "explanation",
}

def validate_extraction_result(result:dict)->ValidateResponse:
    # 缺失字段列表
    missing_fields = []
    # 非法字段列表
    invalid_fields = []

    for field in REQUIRED_FIELDS:
        # 检查缺少的字段
        if field not in result:
            missing_fields.append(field)
            continue
        # 获取当前字段的值
        # 例如 result = {"title": "CLIP 对抗鲁棒性研究"}
        # field = "title"
        # value = result["title"] 就是 value = "CLIP 对抗鲁棒性研究"
        value = result[field]

        #检查值是否为 None
        if value is None:
            missing_fields.append(field)
        # 检查空字符串
        # isinstance(value, str) 判断变量 value 是不是 字符串类型。
        elif isinstance(value, str) and not value.strip():
            missing_fields.append(field)
        # 检查空 keywords
        elif isinstance(value, list) and len(value) == 0 and field == 'keywords':
            missing_fields.append(field)


    # 检查 confidence
    confidence = result.get("confidence")
    if confidence is not None:
        if not isinstance(confidence,(int,float)):
            invalid_fields.append("confidence")
        elif confidence < 0 or confidence > 1:
            invalid_fields.append("confidence")
    # 检查 language
    language = result.get("language")
    if language is not None and language not in ["zh", "en"]:
        invalid_fields.append("language")

    # 检查 doc_type
    doc_type = result.get("doc_type")
    if doc_type is not None and doc_type not in ["technical", "general"]:
        invalid_fields.append("doc_type")

    valid = not missing_fields and not invalid_fields

    if valid:
        message = "结构化结果完整"
    else:
        message = "结构化结果不完整"

    return ValidateResponse(
        valid = valid,
        missing_fields = missing_fields,
        invalid_fields = invalid_fields,
        message = message,
    )

