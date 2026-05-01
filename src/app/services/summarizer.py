from src.app.schemas import ExtractResponse,SummaryResponse

def summary_extract_result(result: ExtractResponse) -> SummaryResponse:
    keyword_text = json_items(result.keywords)
    entities_text = json_items(result.entities)

    summary_text=(
        f"该文本被识别为{result.doc_type}类型,"
        f"语言为{result.language},"
        f"置信度为{result.confidence:.2f},"
        f"来源为{result.source}。"
        f"关键词包括{keyword_text}。"
        f"实体包括{entities_text}。"
    )

    return SummaryResponse(summary_text= summary_text)


def json_items(items:list[str]) -> str:
    if not items:
        return "无"
    return ("、").join(items)
