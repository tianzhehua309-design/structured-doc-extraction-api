from pydantic import BaseModel
from typing import Any

#请求体
class ExtractRequest(BaseModel):
    text: str
    mode : str = "rule"

#响应体
class ExtractResponse(BaseModel):
    title: str
    summary: str
    keywords: list[str]
    language: str
    doc_type:str
    char_count:int
    entities: list[str]
    confidence: float
    source: str
    explanation: str

class ValidateRequest(BaseModel):
    result : dict[str, Any]


class ValidateResponse(BaseModel):
    valid:bool
    missing_fields: list[str]
    invalid_fields: list[str]
    message : str


class HealthResponse(BaseModel):
    status: str

class VersionResponse(BaseModel):
    version: str

class ErrorDetail(BaseModel):
    code: str
    message: str
    retryable: bool

class ErrorResponse(BaseModel):
    error: ErrorDetail

class SummaryRequest(BaseModel):
    result : ExtractResponse

class SummaryResponse(BaseModel):
    summary_text: str
