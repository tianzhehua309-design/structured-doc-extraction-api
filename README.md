# structured-doc-extraction-api

A FastAPI service for structured document extraction.

## Overview

This project provides a structured document extraction API service.

It can convert raw text into structured JSON, validate extraction results, generate summaries from structured results, and support rule-based, mock LLM, and real LLM extraction modes.

The project focuses on backend engineering practices for LLM applications, including unified error handling, request tracing, structured logging, retry/backoff, Docker support, and pytest-based testing.

## Features

- RESTful API based on FastAPI
- Pydantic request and response models
- Unified error response
- Structured JSON logging
- Request tracing with `X-Request-ID`
- Request duration logging with `duration_ms`
- Rule-based extraction mode
- Mock LLM extraction mode
- Real LLM extraction mode
- OpenAI-compatible `/chat/completions` client
- LLM structured output parsing
- Markdown code fence cleanup
- ExtractResponse field validation
- Timeout / retry / backoff for upstream LLM errors
- pytest-based API, service, and client tests
- Docker support
- Demo script with curl examples

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check service health |
| GET | `/version` | Return service version |
| POST | `/extract` | Extract structured information from raw text |
| POST | `/validate` | Validate whether an extraction result is complete and valid |
| POST | `/summarize` | Generate a short summary from an extraction result |

## Extract Modes

The `/extract` endpoint supports three modes.

| Mode | Description | External Dependency |
|---|---|---|
| `rule` | Local rule-based extraction | No |
| `mock_llm` | Local mock LLM extraction for development and tests | No |
| `llm` | Real OpenAI-compatible LLM extraction | Yes |

Default mode is `rule`.

### Rule-based Mode

```json
{
  "text": "这是一个关于 Python 和 FastAPI 的测试文本。",
  "mode": "rule"
}
```

### Mock LLM Mode

```json
{
  "text": "这是一个关于 Python 和 FastAPI 的测试文本。",
  "mode": "mock_llm"
}
```

### Real LLM Mode

```json
{
  "text": "这是一个关于 Python 和 FastAPI 的测试文本。",
  "mode": "llm"
}
```

## Extract Response Fields

The `/extract` endpoint returns the following fields:

| Field | Type | Description |
|---|---|---|
| `title` | string | Extracted title |
| `summary` | string | Short summary |
| `keywords` | array[string] | Extracted keywords |
| `language` | string | Language, such as `zh` or `en` |
| `doc_type` | string | Document type, such as `technical` or `general` |
| `char_count` | integer | Character count of input text |
| `entities` | array[string] | Extracted entities |
| `confidence` | number | Confidence score between 0 and 1 |
| `source` | string | Extraction source, such as `rule_based`, `mock_llm`, or `llm` |
| `explanation` | string | Explanation of extraction result |

## API Examples

### Health Check

Request:

```bash
curl http://127.0.0.1:8000/health
```

Response:

```json
{
  "status": "ok"
}
```

### Version Check

Request:

```bash
curl http://127.0.0.1:8000/version
```

Response:

```json
{
  "version": "v1"
}
```

### Extract - Rule Based

Request:

```bash
curl -X POST "http://127.0.0.1:8000/extract" \
  -H "Content-Type: application/json" \
  -d '{"text":"这是一个关于 Python 和 FastAPI 的测试文本。","mode":"rule"}'
```

Response:

```json
{
  "title": "这是一个关于 Pytho...",
  "summary": "这是对输入文本的摘要这是一个关于 Python 和 FastAPI 的测试文本。",
  "keywords": ["Python", "FastAPI", "API"],
  "language": "zh",
  "doc_type": "technical",
  "char_count": 30,
  "entities": ["Python", "FastAPI", "API"],
  "confidence": 0.9,
  "source": "rule_based",
  "explanation": "语言判定为 zh；文档类型判定为 technical；识别到关键词 ['Python', 'FastAPI', 'API']；识别到实体 ['Python', 'FastAPI', 'API']。"
}
```

### Extract - Mock LLM Mode

Request:

```bash
curl -X POST "http://127.0.0.1:8000/extract" \
  -H "Content-Type: application/json" \
  -d '{"text":"这是一个关于 Python 和 FastAPI 的测试文本。","mode":"mock_llm"}'
```

Response:

```json
{
  "title": "这是一个关于 Pytho...",
  "summary": "这是由 mock LLM 生成的摘要：这是一个关于 Python 和 FastAPI 的测试文本。",
  "keywords": ["Python", "FastAPI"],
  "language": "zh",
  "doc_type": "technical",
  "char_count": 30,
  "entities": ["Python", "FastAPI"],
  "confidence": 0.9,
  "source": "mock_llm",
  "explanation": "该结果由 MockLLMClient 生成，用于本地开发和测试。"
}
```

### Extract - Real LLM Mode

Before using real LLM mode, configure environment variables first.

Request:

```bash
curl -X POST "http://127.0.0.1:8000/extract" \
  -H "Content-Type: application/json" \
  -d '{"text":"这是一个关于 Python 和 FastAPI 的测试文本。","mode":"llm"}'
```

If LLM configuration is missing, the API returns a unified error response.

Example response:

```json
{
  "error": {
    "code": "LLM_NOT_CONFIGURED",
    "message": "LLM_API_KEY 未配置",
    "retryable": false
  }
}
```

### Validate - Complete Result

Request:

```bash
curl -X POST "http://127.0.0.1:8000/validate" \
  -H "Content-Type: application/json" \
  -d '{
    "result": {
      "title": "这是一个关于 Pytho...",
      "summary": "这是对输入文本的摘要",
      "keywords": ["Python", "FastAPI"],
      "language": "zh",
      "doc_type": "technical",
      "char_count": 24,
      "entities": ["Python", "FastAPI"],
      "confidence": 0.9,
      "source": "rule_based",
      "explanation": "语言判定为 zh；文档类型判定为 technical。"
    }
  }'
```

Response:

```json
{
  "valid": true,
  "missing_fields": [],
  "invalid_fields": [],
  "message": "结构化结果完整"
}
```

### Validate - Missing Field

Request:

```bash
curl -X POST "http://127.0.0.1:8000/validate" \
  -H "Content-Type: application/json" \
  -d '{
    "result": {
      "title": "这是一个关于 Pytho...",
      "keywords": ["Python", "FastAPI"],
      "language": "zh",
      "doc_type": "technical",
      "char_count": 24,
      "entities": ["Python", "FastAPI"],
      "confidence": 0.9,
      "source": "rule_based",
      "explanation": "语言判定为 zh；文档类型判定为 technical。"
    }
  }'
```

Response:

```json
{
  "valid": false,
  "missing_fields": ["summary"],
  "invalid_fields": [],
  "message": "结构化结果不完整"
}
```

### Summarize

Request:

```bash
curl -X POST "http://127.0.0.1:8000/summarize" \
  -H "Content-Type: application/json" \
  -d '{
    "result": {
      "title": "这是一个关于 Pytho...",
      "summary": "这是对输入文本的摘要",
      "keywords": ["Python", "FastAPI", "API"],
      "language": "zh",
      "doc_type": "technical",
      "char_count": 24,
      "entities": ["Python", "FastAPI"],
      "confidence": 0.9,
      "source": "rule_based",
      "explanation": "语言判定为 zh；文档类型判定为 technical。"
    }
  }'
```

Response:

```json
{
  "summary_text": "该文本被识别为technical类型,语言为zh,置信度为0.90,来源为rule_based。关键词包括Python、FastAPI、API。实体包括Python、FastAPI。"
}
```

## Error Response

All business and validation errors use a unified response format.

```json
{
  "error": {
    "code": "EMPTY_TEXT",
    "message": "text 不能为空",
    "retryable": false
  }
}
```

## Common Error Codes

| Code | Meaning | Retryable |
|---|---|---|
| `EMPTY_TEXT` | Input text is empty | false |
| `INVALID_REQUEST` | Request body validation failed | false |
| `INVALID_EXTRACT_MODE` | Unsupported extract mode | false |
| `LLM_NOT_CONFIGURED` | Real LLM configuration is missing | false |
| `UPSTREAM_TIMEOUT` | Upstream service timeout | true |
| `UPSTREAM_SERVER_ERROR` | Upstream service returned 5xx | true |
| `UPSTREAM_BAD_REQUEST` | Upstream service returned 4xx | false |
| `UPSTREAM_REQUEST_ERROR` | Upstream request failed | true |
| `UPSTREAM_INVALID_JSON` | Upstream response or LLM content is not valid JSON | true |
| `UPSTREAM_INVALID_RESPONSE` | Upstream response structure or fields are invalid | true |

## LLM Configuration

The real LLM mode uses an OpenAI-compatible `/chat/completions` API.

Required environment variables:

| Variable | Description | Example |
|---|---|---|
| `LLM_BASE_URL` | Base URL of the LLM API | `https://api.deepseek.com` |
| `LLM_API_KEY` | API key for the LLM provider | `sk-xxxx` |
| `LLM_MODEL` | Model name | `deepseek-chat` |
| `LLM_TIMEOUT` | Request timeout in seconds | `30.0` |
| `LLM_MAX_RETRIES` | Max retry count for retryable errors | `2` |
| `LLM_BACKOFF_SECONDS` | Base backoff seconds | `0.2` |

Example:

```bash
export LLM_BASE_URL="https://api.deepseek.com"
export LLM_API_KEY="your-api-key"
export LLM_MODEL="deepseek-chat"
export LLM_TIMEOUT="30.0"
export LLM_MAX_RETRIES="2"
export LLM_BACKOFF_SECONDS="0.2"
```

Then start the service:

```bash
uvicorn src.app.main:app --reload
```

Test real LLM mode:

```bash
curl -X POST "http://127.0.0.1:8000/extract" \
  -H "Content-Type: application/json" \
  -d '{"text":"这是一个关于 Python 和 FastAPI 的测试文本。","mode":"llm"}'
```

## LLM Structured Output

Real LLM mode follows this pipeline:

```text
POST /extract mode=llm
↓
LLMClient calls OpenAI-compatible /chat/completions
↓
Extract choices[0].message.content
↓
Strip Markdown code fences if needed
↓
Parse JSON
↓
Validate fields with ExtractResponse
↓
Return structured JSON
```

The client handles common upstream problems:

- HTTP 4xx / 5xx errors
- timeout
- request errors
- invalid outer JSON
- invalid LLM content JSON
- invalid Chat Completions response structure
- non-dict LLM output
- missing or invalid structured fields

## Request ID Tracing

Each request receives an `X-Request-ID` response header.

The same request ID is also used in structured logs and can be passed to the upstream LLM client.

Example response header:

```text
X-Request-ID: 5f3b6f0d-8b4b-4f1c-b1d2-xxxx
```

Example structured log:

```json
{
  "timestamp": "2026-05-02T12:26:55.970871+00:00",
  "level": "INFO",
  "logger": "src.app.main",
  "message": "request completed",
  "event": "request_completed",
  "request_id": "dd40784c-1475-4380-97e2-e4c7d47298a4",
  "method": "GET",
  "path": "/health",
  "status_code": 200,
  "duration_ms": 7.0
}
```

## Project Structure

```text
structured-doc-extraction-api/
├── Dockerfile
├── README.md
├── requirements.txt
├── .dockerignore
├── .gitignore
├── configs/
├── scripts/
│   └── demo.sh
├── src/
│   ├── __init__.py
│   └── app/
│       ├── __init__.py
│       ├── main.py
│       ├── schemas.py
│       ├── errors.py
│       ├── logger.py
│       ├── settings.py
│       ├── clients/
│       │   ├── __init__.py
│       │   └── llm_client.py
│       └── services/
│           ├── __init__.py
│           ├── extractor.py
│           ├── llm_extractor.py
│           ├── summarizer.py
│           └── validator.py
└── tests/
    ├── __init__.py
    ├── test_api.py
    ├── test_extractor.py
    ├── test_llm_client.py
    ├── test_llm_extractor.py
    ├── test_summarizer.py
    └── test_validator.py
```

## Setup

Create and activate a virtual environment.

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies.

```bash
python -m pip install -r requirements.txt
```

## Run Locally

Start the FastAPI service.

```bash
uvicorn src.app.main:app --reload
```

Service URL:

```text
http://127.0.0.1:8000
```

Interactive API docs:

```text
http://127.0.0.1:8000/docs
```

## Run with Docker

Build the Docker image.

```bash
docker build -t structured-doc-extraction-api .
```

Run the container.

```bash
docker run -p 8000:8000 structured-doc-extraction-api
```

Check health.

```bash
curl http://127.0.0.1:8000/health
```

Test extract endpoint.

```bash
curl -X POST "http://127.0.0.1:8000/extract" \
  -H "Content-Type: application/json" \
  -d '{"text":"这是一个关于 Python 和 FastAPI 的测试文本。","mode":"rule"}'
```

## Run Tests

Run all tests.

```bash
python -m pytest -q
```

Current test coverage includes:

- API endpoint tests
- service-layer tests
- validation logic tests
- summarization tests
- mock LLM client tests
- real LLM client tests
- request ID header tests
- upstream error mapping tests
- retry / backoff tests
- Chat Completions response parsing tests
- LLM structured output validation tests

## Run Demo

Start the service first.

```bash
uvicorn src.app.main:app --reload
```

Then run the demo script.

```bash
bash scripts/demo.sh
```

The demo script covers:

- health check
- version check
- rule-based extraction
- mock LLM extraction
- empty input error
- validation success
- validation failure
- summarization
- real LLM mode without API key

## Development Notes

### Rule-based Extraction

The default `/extract` mode is rule-based.

```json
{
  "text": "这是一个关于 Python 和 FastAPI 的测试文本。"
}
```

### Mock LLM Extraction

You can use mock LLM mode by passing:

```json
{
  "text": "这是一个关于 Python 和 FastAPI 的测试文本。",
  "mode": "mock_llm"
}
```

This mode uses `MockLLMClient` and is designed for local development and testing.

### Real LLM Extraction

You can use real LLM mode by passing:

```json
{
  "text": "这是一个关于 Python 和 FastAPI 的测试文本。",
  "mode": "llm"
}
```

This mode uses `LLMClient` and requires LLM environment variables.

### LLM Client Error Mapping

The real `LLMClient` maps upstream errors into unified `AppError` codes:

- 4xx -> `UPSTREAM_BAD_REQUEST`
- 5xx -> `UPSTREAM_SERVER_ERROR`
- timeout -> `UPSTREAM_TIMEOUT`
- request error -> `UPSTREAM_REQUEST_ERROR`
- invalid JSON -> `UPSTREAM_INVALID_JSON`
- invalid response structure -> `UPSTREAM_INVALID_RESPONSE`

## Current Status

Completed:

- 5 API endpoints
- Pydantic request and response models
- unified error handling
- request ID tracing with `X-Request-ID`
- structured JSON logging
- request duration logging with `duration_ms`
- rule-based extraction mode
- mock LLM extraction mode
- real LLM extraction mode
- OpenAI-compatible `/chat/completions` client
- LLM structured output parsing
- Markdown code fence cleanup
- ExtractResponse field validation
- timeout / retry / backoff for upstream LLM errors
- 40+ pytest tests
- Docker support
- demo script

Planned next:

- richer real-world extraction prompt
- optional frontend demo
- project demo video
- RAG assistant project