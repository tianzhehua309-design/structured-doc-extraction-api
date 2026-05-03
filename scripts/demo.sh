#!/usr/bin/env bash

set -e

BASE_URL="http://127.0.0.1:8000"

echo ""
echo "=============================="
echo "1. Health Check"
echo "=============================="
curl -s "${BASE_URL}/health"
echo ""

echo ""
echo "=============================="
echo "2. Version Check"
echo "=============================="
curl -s "${BASE_URL}/version"
echo ""

echo ""
echo "=============================="
echo "3. Extract - Rule Based"
echo "=============================="
curl -s -X POST "${BASE_URL}/extract" \
  -H "Content-Type: application/json" \
  -d '{"text":"这是一个关于 Python 和 FastAPI 的测试文本。"}'
echo ""

echo ""
echo "=============================="
echo "4. Extract - Mock LLM Mode"
echo "=============================="
curl -s -X POST "${BASE_URL}/extract" \
  -H "Content-Type: application/json" \
  -d '{"text":"这是一个关于 Python 和 FastAPI 的测试文本。","mode":"mock_llm"}'
echo ""

echo ""
echo "=============================="
echo "5. Extract - Empty Text Error"
echo "=============================="
curl -s -X POST "${BASE_URL}/extract" \
  -H "Content-Type: application/json" \
  -d '{"text":"   "}'
echo ""

echo ""
echo "=============================="
echo "6. Validate - Complete Result"
echo "=============================="
curl -s -X POST "${BASE_URL}/validate" \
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
echo ""

echo ""
echo "=============================="
echo "7. Validate - Missing Field"
echo "=============================="
curl -s -X POST "${BASE_URL}/validate" \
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
echo ""

echo ""
echo "=============================="
echo "8. Summarize"
echo "=============================="
curl -s -X POST "${BASE_URL}/summarize" \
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
echo ""

echo ""

echo ""
echo "=============================="
echo "9. Extract - Real LLM Mode Without API Key"
echo "=============================="
curl -s -X POST "${BASE_URL}/extract" \
  -H "Content-Type: application/json" \
  -d '{"text":"这是一个关于 Python 和 FastAPI 的测试文本。","mode":"llm"}'
echo ""
echo "Demo completed."