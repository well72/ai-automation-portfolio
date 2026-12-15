# AI Automation Portfolio

Портфолио проектов по автоматизации бизнес-процессов с использованием LLM. Российский стек: GigaChat, YandexGPT, Ollama, pgvector, n8n.

**Автор:** Валерий Клиценко — AI Automation Engineer / AI-архитектор
**Контакты:** email: well7200@mail.ru · Telegram: @well72

---

## О портфолио

Здесь собраны рабочие кейсы, которые я довёл до продакшена. Каждый кейс — это не «туториал», а решение реальной задачи с обработкой ошибок, fallback-логикой и изоляцией зависимостей.

### Кейсы

| Кейс | Технологии | Что решает |
|------|-----------|------------|
| [`langchain-classifier-service`](./langchain-classifier-service/) | LangChain, FastAPI, Pydantic, Docker Compose | Замена 3 субворкфлоу n8n одним HTTP-микросервисом. Структурированный JSON от LLM через `JsonOutputParser`, каскадный fallback между моделями |
| [`llamaindex-rag`](./llamaindex-rag/) | LlamaIndex, pgvector, Ollama, GigaChat | RAG с постоянным хранением векторов в PostgreSQL. Поиск по базе знаний с русскоязычными документами |

---

## Стек

**AI & LLM:** LangChain (LCEL, Output Parsers, Fallbacks), LlamaIndex (VectorStoreIndex, PGVectorStore), GigaChat, YandexGPT, Ollama (`nomic-embed-text`)

**Автоматизация:** n8n (self-hosted), Webhooks, REST API

**Базы данных:** PostgreSQL, pgvector, SQL

**Разработка:** Python (FastAPI, Pydantic), Docker, Docker Compose, Git

**Голос:** Yandex SpeechKit (STT/TTS)

---

## Архитектура (типовой кейс)

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────────┐
│  n8n        │────▶│  FastAPI     │────▶│  LangChain          │
│  (оркестр.) │     │  (микросервис)│     │  prompt | llm |     │
│             │◀────│              │◀────│  parser             │
└─────────────┘     └──────────────┘     └─────────────────────┘
                                                    │
                                                    ▼
                                            ┌──────────────┐
                                            │  GigaChat    │
                                            │  (gpt2giga)  │
                                            └──────────────┘
```

n8n остаётся оркестратором (вебхуки, Telegram, CRM, файлы). Сложная LLM-логика вынесена в Python-микросервис, который гарантирует структурированный ответ через Pydantic и умеет переключаться между моделями при отказе.

---

## Запуск

Каждый кейс запускается независимо — см. README в соответствующей папке.

```bash
# Пример: langchain-classifier-service
cd langchain-classifier-service
docker compose up -d --build
# Swagger: http://localhost:8000/docs
```
