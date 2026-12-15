from fastapi import FastAPI
from pydantic import BaseModel
import requests
import json
import os

app = FastAPI(title="Classifier API")

class TicketRequest(BaseModel):
    text: str

class TicketClassification(BaseModel):
    category: str
    confidence: float

def call_gigachat(text: str):
    # Обрати внимание: порт 8470!
    url = "http://host.docker.internal:8470/v1/chat/completions"
    headers = {"Content-Type": "application/json", "Authorization": "Bearer dummy"}
    payload = {
        "model": "GigaChat-2-Max",
        "messages": [
            {"role": "system", "content": "Ты — классификатор. Верни ТОЛЬКО JSON с полями category и confidence."},
            {"role": "user", "content": text}
        ],
        "temperature": 0.1, "max_tokens": 100
    }
    response = requests.post(url, headers=headers, json=payload, timeout=30)
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    
    if "```json" in content:
        content = content.split("```json")[1].split("```")[0].strip()
    return json.loads(content)

def call_deepseek(text: str):
    url = "https://api.deepseek.com/v1/chat/completions"
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {os.getenv('DEEPSEEK_API_KEY')}"}
    payload = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": "Ты — классификатор. Верни ТОЛЬКО JSON с полями category и confidence."},
            {"role": "user", "content": text}
        ],
        "temperature": 0.1
    }
    response = requests.post(url, headers=headers, json=payload, timeout=30)
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    if "```json" in content:
        content = content.split("```json")[1].split("```")[0].strip()
    return json.loads(content)

@app.post("/classify", response_model=TicketClassification)
def classify_ticket(request: TicketRequest):
    try:
        print("Пробуем GigaChat...")
        return call_gigachat(request.text)
    except Exception as e:
        print(f"GigaChat упал: {e}. Переключаемся на DeepSeek...")
        try:
            return call_deepseek(request.text)
        except Exception as e2:
            return {"category": "другое", "confidence": 0.0}

@app.get("/health")
def health_check():
    return {"status": "ok"}