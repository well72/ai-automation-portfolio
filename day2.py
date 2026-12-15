from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field

# 1. Инициализируем модель (как вчера)
llm = ChatOpenAI(
    model="GigaChat-2-Max",
    base_url="http://host.docker.internal:8090/v1",
    api_key="dummy",
    temperature=0.1,
)

# 2. Описываем структуру ответа, которую мы хотим получить
class TicketAnalysis(BaseModel):
    category: str = Field(description="Категория заявки: IT, Бухгалтерия, Снабжение, Другое")
    priority: str = Field(description="Приоритет: Высокий, Средний, Низкий")
    summary: str = Field(description="Краткая суть проблемы в 3-5 слов")

# Создаем парсер, который заставит LLM вернуть JSON и превратит его в объект Python
parser = JsonOutputParser(pydantic_object=TicketAnalysis)

# 3. Создаем шаблон промпта
# Обрати внимание на {format_instructions} и {ticket_text} — это переменные
prompt = ChatPromptTemplate.from_messages([
    ("system", "Ты — опытный диспетчер. Твоя задача — проанализировать текст заявки.\n{format_instructions}"),
    ("human", "Вот текст заявки:\n{ticket_text}")
])

# 4. Собираем цепочку (LCEL) с помощью пайпа |
# Промпт -> Модель -> Парсер
chain = prompt | llm | parser

# 5. Тестируем на реальных данных
ticket = "Здравствуйте! У нас вчера сломался принтер в бухгалтерии, а сегодня нужно сдать отчеты. Срочно нужен человек, который починит. Иначе нам всем конец."

print("Отправляем заявку на анализ...\n")

# Запускаем цепочку, передавая переменные
result = chain.invoke({
    "ticket_text": ticket,
    "format_instructions": parser.get_format_instructions()
})

print("Результат (уже как словарь Python):")
print(type(result))  # Покажет <class 'dict'>
print(result)