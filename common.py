import time

import numpy as np
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()
client = genai.Client()

EMBED_MODELS = ["gemini-embedding-001", "gemini-embedding-2"]


def embed(texts, task, models=EMBED_MODELS):
    """Zamienia listę tekstów na wektory (zestawy liczb opisujące znaczenie).
    task: "RETRIEVAL_DOCUMENT" dla bazy, "RETRIEVAL_QUERY" dla pytań."""
    for model in models:
        try:
            vectors = []
            for i in range(0, len(texts), 50):          # wysyłamy po 50 tekstów naraz
                batch = texts[i:i + 50]
                for attempt in range(5):
                    try:
                        res = client.models.embed_content(
                            model=model, contents=batch,
                            config=types.EmbedContentConfig(task_type=task))
                        break
                    except errors.APIError as err:
                        if err.code in (429, 503) and attempt < 4:
                            print("  limit / przeciążenie, czekam 30 s...")
                            time.sleep(30)
                        else:
                            raise
                vectors += [emb.values for emb in res.embeddings]
                print(f"  [{model}] {len(vectors)}/{len(texts)}")
            arr = np.array(vectors, dtype="float32")
            return arr / np.linalg.norm(arr, axis=1, keepdims=True), model
        except errors.APIError as err:
            if err.code in (400, 404):
                print(f"[{model}] nie działa ({err.code}), próbuję następny...")
                continue
            raise
    raise RuntimeError("Żaden model embeddingów nie działa")