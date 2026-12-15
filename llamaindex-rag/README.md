# LlamaIndex RAG with pgvector

RAG-система на LlamaIndex с постоянным хранением векторов в PostgreSQL (pgvector). Поиск по базе знаний на русском языке.

## Стек

- **LlamaIndex** — `VectorStoreIndex`, `PGVectorStore`, `SentenceSplitter`
- **pgvector** — векторное хранилище в PostgreSQL
- **Ollama** — эмбеддинги (`nomic-embed-text`)
- **GigaChat** — генерация ответа (через `gpt2giga`)

## Архитектура

```
Документы → SentenceSplitter → Ollama embeddings → pgvector (PostgreSQL)
                                                       │
Вопрос → embedding → поиск top-k → контекст → GigaChat → ответ
```

## Запуск

### 1. Требования

- Docker + Docker Compose
- PostgreSQL с pgvector (порт 5433)
- Ollama с моделью `nomic-embed-text` (порт 11434)
- `gpt2giga` (порт 8090)

### 2. Настройка

В `llamaindex_pgvector.py` проверь креды PostgreSQL:
```python
db_name = "rag_db"
host = "host.docker.internal"
password = "RagLocal2026"
port = 5433
user = "rag_user"
```

### 3. Запуск

```bash
python llamaindex_pgvector.py
```

## Что реализовано

- Индексация документов в pgvector (постоянное хранение)
- Поиск top-k по векторному сходству
- Генерация ответа на основе контекста через GigaChat
- Нарезка текста по предложениям (`SentenceSplitter`)

## Ограничения и планы

- **Эмбеддинги:** `nomic-embed-text` слабо работает с русским языком — планируется замена на мультиязычную модель
- **Инкрементальная индексация:** пока индексируется весь корпус, планируется дедупликация по хэшу
- **Реранкер:** планируется добавить `bge-reranker` для повышения точности