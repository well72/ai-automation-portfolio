from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

# ВАЖНО: используем host.docker.internal вместо localhost
llm = ChatOpenAI(
    model="GigaChat-2-Max",
    base_url="http://host.docker.internal:8090/v1",
    api_key="dummy",  # gpt2giga не требует реального ключа здесь
    temperature=0.3,
)

messages = [
    SystemMessage(content="Ты — помощник автоматизатора. Отвечай кратко."),
    HumanMessage(content="Объясни в одном предложении, что такое RAG.")
]

print("Отправляю запрос в GigaChat через gpt2giga...")
response = llm.invoke(messages)
print("\nОтвет:")
print(response.content)