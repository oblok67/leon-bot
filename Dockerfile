# Obraz Dockera dla hostingu w chmurze (Render.com albo Hugging Face Space).
FROM python:3.12-slim

# Zwykły użytkownik zamiast root (UID 1000 wymaga Hugging Face)
RUN useradd -m -u 1000 user
USER user
ENV PATH=/home/user/.local/bin:$PATH
WORKDIR /app

COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=user . .
# Klucz GEMINI_API_KEY ustawiamy jako sekret w ustawieniach hostingu, nie w kodzie.
# Port podaje hosting w zmiennej PORT (Render), domyślnie 7860 (Hugging Face).
CMD uvicorn api:app --host 0.0.0.0 --port ${PORT:-7860}
