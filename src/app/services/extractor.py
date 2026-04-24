from src.app.errors import AppError
from src.app.schemas import ExtractResponse

#总入口，负责：清洗输入,处理空文本,调用更小的函数
def extract_structured_info(text: str) -> ExtractResponse:
    clean_text = text.strip()

    if not clean_text:
        raise AppError(
            code =  "EMPTY_TEXT",
            message = "text 不能为空",
            retryable = False,
        )

    title = build_title(clean_text)
    summary = build_summary(clean_text)
    keywords = extract_keywords(clean_text)
    language = detect_language(clean_text)
    doc_type = detect_doc_type(clean_text)
    char_count = count_characters(clean_text)
    entities = extract_entities(clean_text)
    confidence = estimate_confidence(doc_type,keywords,entities)
    source = "rule_based"
    explanation = build_explanation(language,doc_type,keywords,entities)

    return ExtractResponse(
        title=title,
        summary=summary,
        keywords=keywords,
        language=language,
        doc_type=doc_type,
        char_count = char_count,
        entities = entities,
        confidence = confidence,
        source = source,
        explanation = explanation,
    )

# 先用占位逻辑生成标题
def build_title(text: str) -> str:
    short = text[:12].strip()
    if not short:
        return "自动抽取标题"
    return f"{short}..."

# 先做最简单摘要
def build_summary(text: str) -> str:
    return f"这是对输入文本的摘要{text[:30]}"

# 先做一个最小关键词抽取逻辑
def extract_keywords(text: str) -> list[str]:
    candidates = [
        "Python",
        "FastAPI",
        "API",
        "document",
        "text",
        "LLM",
        "RAG",
        "agent",
    ]
    found = [word for word in candidates if word.lower() in text.lower()]
    if not found:
        return ["general"]
    return found


def detect_language(text: str) -> str:
    for char in text:
        if "\u4e00" <= char <= "\u9fff":
            return "zh"
    return "en"

def detect_doc_type(text: str) -> str:
    technical_words = ["Python", "FastAPI", "API", "LLM", "RAG", "agent"]

    for word in technical_words:
        if word.lower() in text.lower():
            return "technical"

    return "general"

def count_characters(text: str) -> int:
    return len(text)

def extract_entities(text: str) -> list[str]:
    candidates = ["Python", "FastAPI", "API", "LLM", "RAG", "agent"]
    found = [word for word in candidates if word.lower() in text.lower()]

    if not found:
        return []
    return found

def estimate_confidence(
        doc_type:str,
        keywords:list[str],
        entities:list[str]) -> float:
    if doc_type == "technical" and (len(keywords) >= 2 or len(entities) >= 2):
        return 0.9
    if doc_type == "technical":
        return 0.75
    return 0.6

def build_explanation(
        language: str,
        doc_type: str,
        keywords: list[str],
        entities: list[str],
)->str:
    return (
        f"语言判定为 {language}；"
        f"文档类型判定为 {doc_type}；"
        f"识别到关键词 {keywords}；"
        f"识别到实体 {entities}。"
    )



