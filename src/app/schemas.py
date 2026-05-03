from pydantic import BaseModel,Field
from typing import Any

#请求体
class ExtractRequest(BaseModel):
    #=Field表示这个字段是必填字段，并且可以附加说明，示例，限制等信息
    text: str = Field(
        ...,
        examples=["这是一个关于python和FastAPI的测试文本"]
    )
    mode : str = Field(
        default="rule",
        examples=["rule"],
        description="Extraction mode: rule,mock_llm, or llm."
    )

#响应体
class ExtractResponse(BaseModel):
    title: str = Field(...,examples=["这是一个关于python..."])
    summary: str = Field(...,examples=["这是对输入文本的摘要"])
    keywords: list[str] =Field(...,examples=[["Python","FastAPI","API"]])
    language: str = Field(...,examples=["zh"])
    doc_type:str = Field(...,examples=["technical"])
    char_count:int = Field(...,examples=[30])
    entities: list[str] = Field(...,examples=[["Python","FastAPI"]])
    confidence: float = Field(...,examples=[0.9])
    source: str = Field(...,examples=["rule_based"])
    explanation: str = Field(...,examples=["语言判定为 zh；文档类型判定为 technical。"])

class ValidateRequest(BaseModel):
    result: dict[str, Any] = Field(
        ...,
        description="Structured extraction result to validate.",
        examples=[
            {
                "title": "这是一个关于 Python...",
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
        ],
    )


class ValidateResponse(BaseModel):
    valid: bool = Field(..., examples=[True])
    missing_fields: list[str] = Field(..., examples=[[]])
    invalid_fields: list[str] = Field(..., examples=[[]])
    message: str = Field(..., examples=["结构化结果完整"])


class HealthResponse(BaseModel):
    status: str

class VersionResponse(BaseModel):
    version: str

class ErrorDetail(BaseModel):
    code: str = Field(...,examples=["EMPTY_TEXT"])
    message: str = Field(...,examples=["text 不能为空"])
    retryable: bool = Field(...,examples=[False])

class ErrorResponse(BaseModel):
    error: ErrorDetail

class SummaryRequest(BaseModel):
    result : ExtractResponse

class SummaryResponse(BaseModel):
    summary_text: str = Field(...,examples=["该文本被识别为technical类型,语言为zh,置信度为0.90,来源为rule_based。"])
