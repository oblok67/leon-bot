import json
from pathlib import Path

import numpy as np

from common import embed

CHUNK_SIZE = 1200          # przybliżony rozmiar jednego fragmentu w znakach
chunks, seen = [], set()


def add(text, source, page):
    text = text.strip()
    if len(text) > 50 and text not in seen:     # pomijamy drobiazgi i powtórki (menu, stopki)
        seen.add(text)
        # Nagłówek z nazwą strony: inaczej we fragmencie z tabelą cen nie widać, którego kierunku dotyczy
        chunks.append({"text": f"[Strona: {page}]\n{text}", "source": source})


# data/raw — strony pobrane przez scrape.py, data/manual — pliki pisane ręcznie (scrape.py ich nie rusza)
for path in sorted(Path("data/raw").glob("*.md")) + sorted(Path("data/manual").glob("*.md")):
    lines = path.read_text(encoding="utf-8").split("\n")
    source = lines[0].replace("ŹRÓDŁO:", "").strip()
    # Nazwa strony: linia "# ..." zaraz po nagłówku, inaczej bierzemy ją z adresu
    if len(lines) > 3 and lines[3].startswith("# "):
        page = lines[3][2:].strip()
    else:
        page = source.rstrip("/").split("/")[-1].replace("-", " ")
    current = ""
    for paragraph in lines[3:]:
        if not paragraph.strip():
            continue
        if len(current) + len(paragraph) > CHUNK_SIZE and current:
            add(current, source, page)
            current = ""
        current += paragraph.strip() + "\n"
    add(current, source, page)

print(f"Kawałków tekstu: {len(chunks)}. Liczę embeddingi...")
vectors, model = embed([c["text"] for c in chunks], "RETRIEVAL_DOCUMENT")

np.save("data/vectors.npy", vectors)
with open("data/index.json", "w", encoding="utf-8") as f:
    json.dump({"model": model, "chunks": chunks}, f, ensure_ascii=False, indent=1)

print(f"Gotowe! Indeks zapisany ({len(chunks)} kawałków, model: {model})")