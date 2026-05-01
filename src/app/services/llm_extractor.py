from src.app.clients.llm_client import MockLLMClient
from src.app.schemas import ExtractResponse

def extract_with_mock_llm(text:str,request_id:str) -> ExtractResponse:
    client = MockLLMClient()
    data = client.extract(text,request_id=request_id)

    # dict 转成 Pydantic 模型
    return ExtractResponse(**data)