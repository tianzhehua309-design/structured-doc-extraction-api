from typing import Any
import json
import time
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
    def __init__(
            self,
            base_url:str,
            api_key:str,
            model:str,
            timeout:float = 3.0,
            max_retries:int =2,
            backoff_seconds:float= 0.2) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self.max_retries = max_retries
        self.backoff_seconds = backoff_seconds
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
        max_attempts = self.max_retries+1
        last_error : AppError | None = None

        for attempt in range(1,max_attempts+1):
            try:
                return self._extract_once(text=text,headers=headers)
            except AppError as exc:
                last_error = exc

                if not exc.retryable:
                    raise
                if attempt >= max_attempts:
                    raise
                sleep_time = self.backoff_seconds*attempt
                time.sleep(sleep_time)
        if last_error is not None:
            raise last_error
        raise AppError(
            code="UPSTREAM_REQUEST_ERROR",
            message="上游服务请求失败",
            retryable=True,
        )


    def _extract_once(
            self,
            text:str,
            headers:dict[str,str],
    )-> dict[str,Any]:
        request_headers = {
            **headers,
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "你是一个结构化信息抽取助手。"
                        "你必须只返回合法 JSON，不要返回 Markdown，不要返回解释文字。"
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        "请从下面文本中抽取结构化信息，返回 JSON，字段必须包含："
                        "title, summary, keywords, language, doc_type, char_count, "
                        "entities, confidence, source, explanation。\n\n"
                        "字段要求：\n"
                        "- title: 简短标题\n"
                        "- summary: 一句话摘要\n"
                        "- keywords: 字符串数组\n"
                        "- language: zh 或 en\n"
                        "- doc_type: technical 或 general\n"
                        "- char_count: 输入文本字符数\n"
                        "- entities: 字符串数组\n"
                        "- confidence: 0 到 1 之间的小数\n"
                        "- source: 固定为 llm\n"
                        "- explanation: 简短说明\n\n"
                        f"文本：{text}"
                    ),
                },
            ],
            "thinking": {"type": "disabled"},
            "response_format": {"type": "json_object"},
            "max_tokens": 512,
            "temperature": 0,
            "stream": False,
        }
        try:
            response = httpx.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                headers=request_headers,
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()

        except httpx.TimeoutException:
            raise AppError(
                code = "UPSTREAM_TIMEOUT",
                message= "上游服务请求超时",
                retryable=True,
            )
        except httpx.HTTPStatusError as exc:
            status_code = exc.response.status_code
            error_text = exc.response.text

            if status_code == 429:
                raise AppError(
                    code="UPSTREAM_RATE_LIMITED",
                    message=f"上游服务触发限流或额度不足：{error_text}",
                    retryable=True,
                )

            if status_code >= 500:
                raise AppError(
                    code="UPSTREAM_SERVER_ERROR",
                    message=f"上游服务返回异常代码{status_code}: {error_text}",
                    retryable=True,
                )

            raise AppError(
                code="UPSTREAM_BAD_REQUEST",
                message=f"上游服务返回异常代码{status_code}: {error_text}",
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

        content = self._extract_messages_content(data)
        return self._parse_llm_json(content)

    def _extract_messages_content(self,data: dict[str,Any]) -> str:
        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError,TypeError):
            raise AppError(
                code="UPSTREAM_INVALID_RESPONSE",
                message="上游服务返回结构不合法",
                retryable=True,
            )

        if not isinstance(content,str) or not content.strip():
            raise AppError(
                code="UPSTREAM_INVALID_RESPONSE",
                message="上游服务返回内容为空",
                retryable=True,
            )

        return content.strip()

    def _parse_llm_json(self,content:str) -> dict[str,Any]:
        cleaned = self._strip_code_fence(content)

        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError:
            raise AppError(
                code="UPSTREAM_INVALID_JSON",
                message="上游 LLM 返回的内容不合法 JSON",
                retryable=True,
            )

        if not isinstance(data,dict):
            raise AppError(
                code="UPSTREAM_INVALID_RESPONSE",
                message="上游 LLM 返回结构不合法",
                retryable=True,
            )

        data["source"] = "llm"
        return data

    def _strip_code_fence(self,content:str) -> str:
        text = content.strip()

        if text.startswith("```"):
            lines = text.splitlines()

            if lines and lines[0].startswith("```"):
                lines = lines[1:]

            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]

            text = "\n".join(lines).strip()
        return text

    def _buid_messages(self,text:str) -> list[dict[str,Any]]:
        return[
            {
                "role":"system",
                "content":(
                    "你是一个结构化信息抽取助手。"
                    "你必须只返回合法JSON，不要返回Markdown，不要返回解释文字"
                )
            },
            {
                "role":"user",
                "content":(
                    "请从下面文本中抽取结构化信息，返回JSON，字段必须包含："
                    "title, summary, keywords, language, doc_type, char_count, "
                    "entities, confidence, source, explanation。\n\n"
                    "字段要求：\n"
                    "- title: 简短标题\n"
                    "- summary: 一句话摘要\n"
                    "- keywords: 字符串数组\n"
                    "- language: zh 或 en\n"
                    "- doc_type: technical 或 general\n"
                    "- char_count: 输入文本字符数\n"
                    "- entities: 字符串数组\n"
                    "- confidence: 0 到 1 之间的小数\n"
                    "- source: 固定为 llm\n"
                    "- explanation: 简短说明\n\n"
                    f"文本：{text}"
                )
            }
        ]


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
