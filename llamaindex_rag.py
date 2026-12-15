from llama_index.core import VectorStoreIndex, Document, Settings
from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.llms.openai_like import OpenAILike

# --- 1. Настройка эмбеддингов (оставляем Ollama) ---
Settings.embed_model = OllamaEmbedding(
    model_name="nomic-embed-text:latest",
    base_url="http://host.docker.internal:11434"
)

# --- 2. Настройка LLM (GigaChat через gpt2giga) ---
Settings.llm = OpenAILike(
    model="GigaChat-2-Max",
    api_base="http://host.docker.internal:8090/v1",
    api_key="dummy",
    is_chat_model=True,
    temperature=0.1,
    request_timeout=120.0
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

# --- 4. Индекс ---
print("Строим индекс...")
index = VectorStoreIndex.from_documents(documents)

# --- 5. Запрос с увеличенным top_k ---
question = "Сколько стоит унитаз подвесной и есть ли на него гарантия?"
print(f"Вопрос: {question}\n")

# Достаем ВСЕ 8 документов, чтобы GigaChat точно увидел нужный
query_engine = index.as_query_engine(similarity_top_k=8)
response = query_engine.query(question)
print(f"Ответ GigaChat:\n{response}")