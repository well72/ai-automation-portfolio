import requests
import json
import os

def call_gigachat(text):
    # ... (твой успешный код с requests к gpt2giga на 8470) ...
    return json.loads(content)

def call_deepseek(text):
    url = "https://api.deepseek.com/v1/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {os.getenv('DEEPSEEK_API_KEY')}"
    }
    payload = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": "Ты — классификатор... Верни JSON."},
            {"role": "user", "content": text}
        ],
        "temperature": 0.1
    }
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        result = response.json()
        content = result["choices"][0]["message"]["content"]
        # Очистка от markdown, если есть
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        return json.loads(content)
    except Exception as e:
        return None

def classify_ticket(text: str):
    # 1. Пробуем GigaChat
    try:
        print("Пробуем GigaChat...")
        return call_gigachat(text)
    except Exception as e:
        print(f"GigaChat упал: {e}. Переключаемся на DeepSeek...")
        # 2. Если GigaChat упал, пробуем DeepSeek
        result = call_deepseek(text)
        if result:
            return result
        else:
            return {"category": "другое", "confidence": 0.0, "error": "Все модели упали"}