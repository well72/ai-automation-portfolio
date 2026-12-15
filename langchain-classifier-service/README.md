# LangChain Classifier Service

Микросервис классификации клиентских заявок на LangChain + FastAPI. Заменяет 3 субворкфлоу n8n одним HTTP-запросом.

## Проблема

В n8n классификация заявок была реализована через 3 субворкфлоу:
- `Classifier Adapter` — выбор провайдера
- `Classifier (GigaChat)` — вызов GigaChat
- `Classifier (Yandex)` — fallback на YandexGPT

Проблемы:
- Хрупкий парсинг JSON (ручное срезание markdown-обёрток через `try/catch` в JS)
- Дублирование кода для каждого провайдера
- Нет гарантии структуры ответа (модель могла вернуть что угодно)

## Решение

Один Python-микросервис на LangChain + FastAPI:
- `JsonOutputParser` + Pydantic гарантируют структуру ответа
- `with_fallbacks()` переключает модели при отказе
- FastAPI отдаёт готовый JSON по HTTP

## Стек

- **LangChain** — `ChatOpenAI`, `ChatPromptTemplate`, `JsonOutputParser`, `with_fallbacks`
- **Pydantic** — схема ответа (`TicketClassification`)
- **FastAPI** — HTTP-эндпоинт `/classify`
- **Docker Compose** — запуск одной командой
- **GigaChat** через `gpt2giga` (OpenAI-совместимый endpoint)

## Архитектура

```
n8n (Webhook) → HTTP Request → FastAPI /classify → LangChain → GigaChat
                                      │
                                      ▼
                              {"category": "...", "confidence": 0.95}
```

## Запуск

### 1. Требования

- Docker + Docker Compose
- Запущенный `gpt2giga` на порту 8090 (см. основной репозиторий)

### 2. Запуск

```bash
docker compose up -d --build
```

### 3. Проверка

Swagger: http://localhost:8000/docs

```bash
curl -X POST http://localhost:8000/classify \
  -H "Content-Type: application/json" \
  -d '{"text": "Хочу заказать 10 виджетов"}'
```

Ответ:
```json
{"category": "заказ", "confidence": 1.0}
```

## Интеграция с n8n

В n8n:
1. Нода **HTTP Request** → `POST http://host.docker.internal:8000/classify`
2. Body: `{"text": "{{ $json.message }}"}`
3. Нода **Code** — склейка ответа с исходными данными (chat_id и т.д.)

## Что даёт

- **Надёжность:** Pydantic гарантирует структуру, LangChain ретраит при невалидном JSON
- **Расширяемость:** добавить нового провайдера — 3 строки кода, а не новый субворкфлоу
- **Тестируемость:** можно прогнать 1000 заявок и посчитать точность