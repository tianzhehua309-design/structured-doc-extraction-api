# structured-doc-extraction-api

A FastAPI service for structured document extraction.

## Overview

This project provides a structured document extraction API service.

It can:

- Convert raw text into structured JSON
- Validate whether an extraction result is complete and valid
- Generate a short natural-language summary from an extraction result
- Return unified error responses
- Trace each request with `X-Request-ID`
- Run locally or with Docker
- Provide a demo script for quick testing

## Features

- RESTful API based on FastAPI
- Pydantic request and response models
- Unified error response
- Structured JSON logging
- Request tracing with `X-Request-ID`
- Rule-based extraction
- Mock LLM extraction mode
- LLM client with timeout and upstream error mapping
- pytest-based API, service, and client tests
- Docker support
- Demo script with curl examples

## API Endpoints

- `GET /health`: Check service health.
- `GET /version`: Return service version.
- `POST /extract`: Extract structured information from raw text.
- `POST /validate`: Validate whether an extraction result is complete and valid.
- `POST /summarize`: Generate a short summary from an extraction result.

## Extract Response Fields

The `/extract` endpoint returns:

- `title`
- `summary`
- `keywords`
- `language`
- `doc_type`
- `char_count`
- `entities`
- `confidence`
- `source`
- `explanation`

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
  -d '{"text":"这是一个关于 Python 和 FastAPI 的测试文本。"}'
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

All business and validation errors use a unified response format:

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
| `UPSTREAM_TIMEOUT` | Upstream service timeout | true |
| `UPSTREAM_SERVER_ERROR` | Upstream service returned 5xx | true |
| `UPSTREAM_BAD_REQUEST` | Upstream service returned 4xx | false |
| `UPSTREAM_REQUEST_ERROR` | Upstream request failed | true |
| `UPSTREAM_INVALID_JSON` | Upstream response is not valid JSON | true |
| `UPSTREAM_INVALID_RESPONSE` | Upstream response structure is invalid | true |

## Project Structure

```text
structured-doc-extraction-api/
├── Dockerfile
├── README.md
├── requirements.txt
├── .dockerignore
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

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run Locally

Start the FastAPI service:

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

Build the Docker image:

```bash
docker build -t structured-doc-extraction-api .
```

Run the container:

```bash
docker run -p 8000:8000 structured-doc-extraction-api
```

Check health:

```bash
curl http://127.0.0.1:8000/health
```

Test extract endpoint:

```bash
curl -X POST "http://127.0.0.1:8000/extract" \
  -H "Content-Type: application/json" \
  -d '{"text":"这是一个关于 Python 和 FastAPI 的测试文本。"}'
```

## Run Tests

Run all tests:

```bash
python -m pytest -q
```

Current test coverage includes:

- API endpoint tests
- service-layer tests
- validation logic tests
- summarization tests
- mock LLM client tests
- real LLM client error mapping tests
- request ID header tests
- upstream error mapping tests

## Run Demo

Start the service first:

```bash
uvicorn src.app.main:app --reload
```

Then run the demo script:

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

## Request ID Tracing

Each request receives an `X-Request-ID` response header.

The same request ID is also used in structured logs and can be passed to the upstream LLM client.

Example response header:

```text
X-Request-ID: 5f3b6f0d-8b4b-4f1c-b1d2-xxxx
```

## Development Notes

### Rule-based Extraction

The default `/extract` mode is rule-based:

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
- request ID tracing
- structured JSON logging
- rule-based extraction
- mock LLM extraction mode
- validation service
- summarization service
- LLM client error mapping
- 30+ pytest tests
- Docker support
- demo script

Planned next:

- retry and backoff for retryable upstream errors
- richer OpenAPI examples
- request duration logging
- v1.0 project tag
- demo video
