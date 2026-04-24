from pydantic import BaseModel

#请求体
class ExtractRequest(BaseModel):
    text: str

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