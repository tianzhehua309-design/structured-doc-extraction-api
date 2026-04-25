# structured-doc-extraction-api

A FastAPI service for structured document extraction.

## Overview
This project is a backend API service that converts raw text into structured extraction results.
It is built with FastAPI and currently includes validation, unified error handling, structured logging, request tracing, and automated tests.

## Features
- `GET /health`: Check whether the service is running normally.
- `GET /version`: Return the current service version.
- `POST /extract`: Receive raw text and return structured extraction results.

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
  "text": "这是一个关于 Python 和 FastAPI 的示例文档"
}
```

#### Response

```json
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
```

### Business Error Example

#### Request

```json
{
  "text": "   "
}
```

#### Response

```json
{
  "error": {
    "code": "EMPTY_TEXT",
    "message": "text 不能为空",
    "retryable": false
  }
}
```

### Validation Error Example

#### Request

```json
{}
```

#### Response

```json
{
  "error": {
    "code": "INVALID_REQUEST",
    "message": "请求体校验失败",
    "retryable": false
  }
}
```

## Current Status

Completed in current version:

* FastAPI basic service
* Pydantic request/response models
* unified error handling
* structured logging
* request tracing
* service-layer extraction logic
* rule-based structured extraction
* API and service tests

Planned next:

* richer extraction logic
* document upload support
* LLM-based structured output
* Docker support
* deployment guide
