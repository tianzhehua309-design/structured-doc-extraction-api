# structured-doc-extraction-api

A FastAPI service for structured document extraction.

## Overview

This project is a backend API service for extracting structured information from raw text.

Current version focuses on:
- FastAPI service skeleton
- request/response models with Pydantic
- unified error response
- structured JSON logging
- request tracing with `X-Request-ID`
- pytest-based API tests

## Features

- `GET /health`  
  Check whether the service is running normally.

- `GET /version`  
  Return the current service version.

- `POST /extract`  
  Receive raw text and return structured extraction results.

## API Example

### POST /extract

Request:

```json
{
  "text": "这是一个关于 Python 和 FastAPI 的示例文档，用于演示结构化抽取接口。"
}

Response:

{
  "title": "示例标题",
  "summary": "这是对输入文本的摘要：这是一个关于 Python 和 Fast",
  "keywords": ["关键词1", "关键词2"]
}
Business Error Example

Request:

{
  "text": "   "
}

Response:

{
  "error": {
    "code": "EMPTY_TEXT",
    "message": "text 不能为空",
    "retryable": false
  }
}
Validation Error Example

Request:

{}

Response:

{
  "error": {
    "code": "INVALID_REQUEST",
    "message": "请求体校验失败",
    "retryable": false
  }
}
Project Structure
structured-doc-extraction-api/
├── src/
│   ├── __init__.py
│   └── app/
│       ├── __init__.py
│       ├── errors.py
│       ├── logger.py
│       ├── main.py
│       └── schemas.py
├── tests/
│   ├── __init__.py
│   └── test_api.py
├── configs/
├── .gitignore
├── README.md
└── requirements.txt
Setup

Create and activate virtual environment:

python -m venv .venv
source .venv/bin/activate

Install dependencies:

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
API tests

Planned next:

richer extraction logic
document upload support
Docker support
more complete README and deployment guide