from typing import Any
import httpx
from src.app.errors import AppError


# 这个是以后接真实上游 API 用的。
# 它会真正发 HTTP 请求：httpx.post(...)
#然后处理：
# timeout
# 4xx
# 5xx
# 网络错误
# 非法 JSON
# 返回结构错误
class LLMClient:
    def __init__(self, base_url:str,timeout:float = 0.3) -> None:
        self.base_url = base_url
        self.timeout = timeout
    def extract(self,text:str,request_id:str | None = None) -> dict[str,Any]:
        if not text.strip():
            raise AppError(
            code="EMPTY_TEXT",
            message="text 不能为空",
            retryable=False,
            )

        headers = {}
        if request_id:
            headers["X-Request-ID"] = request_id
        try:
            response = httpx.post(
                f"{self.base_url}/extract",
                json={"text":text},
                headers=headers,
                timeout=self.timeout
            )
            response.raise_for_status()
            data = response.json()

        # TimeoutException 是 timeout 错误的基类
        except httpx.TimeoutException:
            raise AppError(
                code="UPSTREAM_TIMEOUT",
                message="上游服务请求超时",
                retryable=True,
            )

        # HTTPStatusError 会在 raise_for_status() 遇到非 2xx 状态码时抛出，并带有 resp
        except httpx.HTTPStatusError as exc:
            status_code = exc.response.status_code

            if status_code >= 500:
                raise AppError(
                    code="UPSTREAM_SERVER_ERROR",
                    message=f"上游服务返回异常状态码: {status_code}",
                    retryable=True,
                )

            raise AppError(
                code="UPSTREAM_BAD_REQUEST",
                message=f"上游服务返回异常状态码: {status_code}",
                retryable=False,
            )

        except httpx.RequestError:
            raise AppError(
                code="UPSTREAM_REQUEST_ERROR",
                message="上游服务请求失败",
                retryable=True,
            )

        except ValueError:
            raise AppError(
                code="UPSTREAM_INVALID_JSON",
                message="上游服务返回的不是合法 JSON",
                retryable=True,
            )

        if not isinstance(data, dict):
            raise AppError(
                code="UPSTREAM_INVALID_RESPONSE",
                message="上游服务返回结构不合法",
                retryable=True,
            )

        return data
# 这个是现在本地开发用的。
# 它不发真实 HTTP 请求，只返回一份模拟结构化结果。
# 为什么需要它？
# 因为现在你还不需要马上依赖真实大模型 API。先用 mock 保证
# 项目结构对
# 返回结构对
# 测试可以写
# 后面可以平滑切换到真实 client
class MockLLMClient():
    def extract(self,text:str,request_id:str | None = None) -> dict[str,Any]:
        cleaned_text = text.strip()

        if not cleaned_text:
            raise AppError(
                code="EMPTY_TEXT",
                message="text 不能为空",
                retryable=False,
            )

        return {
            "title": f"{cleaned_text[:12]}...",
            "summary": f"这是由 mock LLM 生成的摘要：{cleaned_text[:30]}",
            "keywords": ["Python", "FastAPI"],
            "language": "zh" if contains_chinese(cleaned_text) else "en",
            "doc_type": "technical",
            "char_count": len(cleaned_text),
            "entities": ["Python", "FastAPI"],
            "confidence": 0.9,
            "source": "mock_llm",
            "explanation": "该结果由 MockLLMClient 生成，用于本地开发和测试。",
        }

def contains_chinese(text: str) -> bool:
    for char in text:
        if "\u4e00" <= char <= "\u9fff":
            return True
    return False
