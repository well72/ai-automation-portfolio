from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from dotenv import load_dotenv
import os

load_dotenv()

# 1. Определяем структуру ответа, которую мы ЖДЕМ от модели
class TicketClassification(BaseModel):
    category: str = Field(
        description="Категория: заказ, вопрос, жалоба, запись, другое"
    )
    confidence: float = Field(description="Уверенность от 0.0 до 1.0")

parser = JsonOutputParser(pydantic_object=TicketClassification)

# 2. Создаем промпт (один для всех моделей)
prompt = ChatPromptTemplate.from_messages([
    ("system", "Ты — классификатор клиентских заявок. Определи категорию и уверенность.\n{format_instructions}"),
    ("human", "{text}")
])

# 3. Настраиваем GigaChat (основной)
llm_gigachat = ChatOpenAI(
    model="GigaChat-2-Max",
    base_url="http://host.docker.internal:8470/v1",
    api_key="dummy",
    temperature=0.1,
    max_tokens=100,
)

# 4. Настраиваем YandexGPT (fallback)
# В LangChain есть поддержка Yandex, но через OpenAI-совместимый API это делается так:
# llm_yandex = ChatOpenAI(
  #  model="gpt://b1g153nip1al5271sghd/yandexgpt-5-lite/latest",
  # base_url="https://llm.api.cloud.yandex.net/foundationModels/v1/",
  #  api_key=os.getenv("YANDEX_API_KEY"), # Ключ нужно будет положить в .env
  #  temperature=0.1,
  #  max_tokens=100,
# )

# 4.1. Настраиваем DeepSeek (второй fallback)
llm_deepseek = ChatOpenAI(
    model="deepseek-chat",
    base_url="https://api.deepseek.com/v1",
    api_key=os.getenv("DEEPSEEK_API_KEY"), # Ключ в .env
    temperature=0.1,
    max_tokens=100,
)

# 5. Собираем цепочки через LCEL
# Главная фишка: .with_fallbacks() 
chain_gigachat = prompt | llm_gigachat | parser
# chain_yandex = prompt | llm_yandex | parser

# Итоговая цепочка: пробуем GigaChat, если ошибка — идем в Yandex
final_chain = chain_gigachat

# 6. Функция для вызова
def classify_ticket(text: str):
    try:
        result = final_chain.invoke({
            "text": text,
            "format_instructions": parser.get_format_instructions()
        })
        return result
    except Exception as e:
        # Если упали оба провайдера
        return {"category": "другое", "confidence": 0.0, "error": str(e)}

# Тест
if __name__ == "__main__":
    test_text = "Здравствуйте! Хочу заказать у вас 10 виджетов. Сколько будет стоить?"
    print(f"Анализируем: {test_text}\n")
    result = classify_ticket(test_text)
    print("Результат:", result)