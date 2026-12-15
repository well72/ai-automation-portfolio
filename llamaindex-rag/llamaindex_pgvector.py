from llama_index.core import VectorStoreIndex, Document, Settings, StorageContext
from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.llms.openai_like import OpenAILike
from llama_index.vector_stores.postgres import PGVectorStore
from sqlalchemy import make_url

# --- 1. Настройка моделей ---
Settings.embed_model = OllamaEmbedding(
    model_name="nomic-embed-text:latest",
    base_url="http://host.docker.internal:11434"
)

Settings.llm = OpenAILike(
    model="GigaChat-2-Max",
    api_base="http://host.docker.internal:8090/v1",
    api_key="dummy",
    is_chat_model=True,
    temperature=0.1,
)

# --- 2. Настройка Postgres ---
db_name = "rag_db"
host = "host.docker.internal"
password = "RagLocal2026"
port = 5433
user = "rag_user"
table_name = "llamaindex_vectors"

# Обрати внимание: здесь мы используем правильные user и password
connection_string = f"postgresql://{user}:{password}@{host}:{port}/{db_name}"

# Создаем хранилище
vector_store = PGVectorStore.from_params(
    database=db_name,
    host=host,
    password=password,
    port=port,
    user=user,
    table_name=table_name,
    embed_dim=768, 
)

# --- 3. Документы ---
texts = [
    "Смеситель для кухни IDDIS Fiord FCFR01. Цена: 2900 рублей. В наличии. Гарантия 5 лет.",
    "Смеситель для ванной Grohe Eurosmart 33202002. Цена: 7800 рублей. В наличии.",
    "Унитаз подвесной Jacob Delafon Oxugene E12630. Цена: 9990 рублей. В наличии.",
    "Унитаз напольный Sanita Luxe Rimless. Цена: 5500 рублей. В наличии.",
    "Умывальник Ceramika Biala Lilliput. Цена: 2800 рублей. В наличии.",
    "Умывальник Roca Victoria 327480. Цена: 3900 рублей. В наличии.",
    "Плитка керамическая Kerama Marazzi «Аква». Цена: 1500 рублей за кв.м. В наличии.",
    "Кран шаровой Bugatti 304. Цена: 800 рублей. В наличии."
]
documents = [Document(text=t) for t in texts]

# --- 4. Создаем индекс и сохраняем в Postgres ---
storage_context = StorageContext.from_defaults(vector_store=vector_store)
print("Строим индекс и сохраняем в Postgres...")
index = VectorStoreIndex.from_documents(documents, storage_context=storage_context)
print("Успешно сохранено!")

# --- 5. Задаем вопрос ---
question = "Сколько стоит унитаз подвесной?"
print(f"Вопрос: {question}\n")

query_engine = index.as_query_engine(similarity_top_k=3)
response = query_engine.query(question)
print(f"Ответ:\n{response}")