# API dla frontendu: przyjmuje pytanie przez HTTP i zwraca odpowiedź bota w JSON.
# Uruchomienie lokalnie: uvicorn api:app --reload   (adres http://127.0.0.1:8000, dokumentacja /docs)
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from bot import answer   # przy imporcie bot.py wczytuje indeks z data/

app = FastAPI(title="Leon – asystent rekrutacji ALK")

# CORS: pozwalamy przeglądarce wołać API ze strony frontendu, która jest pod innym adresem
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class Question(BaseModel):
    # Limit długości: puste i ogromne pytania odrzucamy, nie zużywając limitu Gemini
    question: str = Field(min_length=1, max_length=500)


@app.get("/")
def health():
    """Sprawdzenie, czy serwer działa (przy okazji budzi go w chmurze)."""
    return {"status": "ok"}


@app.post("/chat")
def chat(q: Question):
    """Pytanie → {"answer": str, "sources": [url, ...]}"""
    # Zwykły def, nie async: FastAPI uruchomi answer() w osobnym wątku,
    # i gdy bot czeka na Gemini, serwer może przyjmować inne zapytania
    return answer(q.question.strip())
