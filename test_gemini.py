from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()
client = genai.Client()

# Próbujemy modele po kolei: jeśli jeden jest przeciążony lub niedostępny, bierzemy następny
MODELS = ["gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.6-flash", "gemini-3.5-flash"]

for model in MODELS:
    try:
        response = client.models.generate_content(
            model=model,
            contents="Przedstaw się jednym zdaniem po polsku jako bot uczelni ALK o imieniu Leon.",
        )
        print(f"[{model}] {response.text}")
        break                      # mamy odpowiedź, dalej nie próbujemy
    except errors.APIError as e:
        print(f"[{model}] nie działa ({e.code}), próbuję następny...")