# structured-doc-extraction-api

A FastAPI service for structured document extraction with rule-based analysis, request tracing, and automated tests.

## Overview

This project is a backend API service that converts raw text into structured extraction results.

Current version includes:
- FastAPI service skeleton
- request/response validation with Pydantic
- unified error response
- structured JSON logging
- request tracing with `X-Request-ID`
- service-layer business logic
- rule-based extraction
- pytest-based API and service tests

## Features

- `GET /health`  
  Check whether the service is running normally.

- `GET /version`  
  Return the current service version.

- `POST /extract`  
  Receive raw text and return structured extraction results.

## Extracted Fields

The `/extract` endpoint currently returns:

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

## API Example

### POST /extract

#### Request

```json
{
  "text": "这是一个关于 Python 和 FastAPI 的示例文档。"
}
Response
{
  "title": "这是一个关于 Pytho...",
  "summary": "这是对输入文本的摘要：这是一个关于 Python 和 FastAPI 的示例",
  "keywords": ["Python", "FastAPI", "API"],
  "language": "zh",
  "doc_type": "technical",
  "char_count": 24,
  "entities": ["Python", "FastAPI", "API"],
  "confidence": 0.9,
  "source": "rule_based",
  "explanation": "语言判定为 zh；文档类型判定为 technical；识别到关键词 ['Python', 'FastAPI', 'API']；识别到实体 ['Python', 'FastAPI', 'API']。"
}
Business Error Example
Request
{
  "text": "   "
}
Response
{
  "error": {
    "code": "EMPTY_TEXT",
    "message": "text 不能为空",
    "retryable": false
  }
}
Validation Error Example
Request
{}
Response
{
  "error": {
    "code": "INVALID_REQUEST",
    "message": "请求体校验失败",
    "retryable": false
  }
}
Quick Demo

Run the following command after starting the service:

curl -X POST "http://127.0.0.1:8000/extract" \
  -H "Content-Type: application/json" \
  -d '{"text":"这是一个关于 Python 和 FastAPI 的示例文档。"}'
Project Structure
structured-doc-extraction-api/
├── src/
│   ├── __init__.py
│   └── app/
│       ├── __init__.py
│       ├── errors.py
│       ├── logger.py
│       ├── main.py
│       ├── schemas.py
│       └── services/
│           ├── __init__.py
│           └── extractor.py
├── tests/
│   ├── __init__.py
│   ├── test_api.py
│   └── test_extractor.py
├── configs/
├── .gitignore
├── README.md
└── requirements.txt
Setup
Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate
Install dependencies
python -m pip install -r requirements.txt
Run the Service
uvicorn src.app.main:app --reload

Service will be available at:

http://127.0.0.1:8000

Interactive API docs:

http://127.0.0.1:8000/docs
Run Tests
python -m pytest -q
Current Status

Completed in current version:

FastAPI basic service
Pydantic request/response models
unified error handling
structured logging
request tracing
service-layer extraction logic
rule-based structured extraction
API and service tests

Planned next:

richer extraction logic
document upload support
LLM-based structured output
Docker support
deployment guide