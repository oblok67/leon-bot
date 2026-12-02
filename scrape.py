import csv
import io
import re
from datetime import date
from pathlib import Path

import requests
import trafilatura
from pypdf import PdfReader

OUT_DIR = Path("data/raw")
OUT_DIR.mkdir(parents=True, exist_ok=True)       # tworzymy folder na teksty
# Usuwamy stare teksty: jeśli stronę usunięto z urls.txt, jej plik nie może zostać w bazie
for old in OUT_DIR.glob("*.md"):
    old.unlink()
HEADERS = {"User-Agent": "Mozilla/5.0 (projekt studencki ALK)"}

# Cloudflare ukrywa e-maile: w HTML jest data-cfemail="<hex>", pierwszy bajt to klucz, reszta to XOR z nim
CF_EMAIL = re.compile(r'<(a|span)[^>]*data-cfemail="([0-9a-fA-F]+)"[^>]*>.*?</\1>', re.S)


def decode_cf_email(match):
    data = bytes.fromhex(match.group(2))
    return bytes(b ^ data[0] for b in data[1:]).decode("utf-8")

urls = [line.strip() for line in open("urls.txt", encoding="utf-8")
        if line.strip() and not line.startswith("#")]

report = []
for i, url in enumerate(urls, start=1):
    print(f"[{i}/{len(urls)}] {url}")
    try:
        resp = requests.get(url, headers=HEADERS, timeout=20)
    except requests.RequestException as e:
        report.append([url, "BŁĄD", "", 0, f"nie działa: {e.__class__.__name__}"])
        continue

    if resp.status_code != 200:
        report.append([url, resp.status_code, "", 0, "nie działa"])
        continue

    # PDF czytamy przez pypdf, zwykłą stronę przez trafilatura
    if url.lower().endswith(".pdf") or "pdf" in resp.headers.get("Content-Type", ""):
        reader = PdfReader(io.BytesIO(resp.content))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    else:
        html = CF_EMAIL.sub(decode_cf_email, resp.text)   # przywracamy prawdziwe adresy e-mail
        text = trafilatura.extract(html, include_tables=True) or ""
        # Nazwę strony z <title> ("Zarządzanie | Akademia ...") wstawiamy jako pierwszą linię: build_index robi z niej nagłówek fragmentów
        title = re.search(r"<title>(.*?)</title>", html, re.S)
        if title:
            text = f"# {title.group(1).split('|')[0].strip()}\n{text}"

    # Podejrzane miejsca: mało tekstu albo stare lata akademickie
    notes = []
    if len(text) < 300:
        notes.append("MAŁO TEKSTU")
    old_years = set(re.findall(r"20(?:1\d|2[0-5])/20\d\d", text))
    if old_years and "2026/2027" not in text:
        notes.append("STARE LATA: " + ", ".join(sorted(old_years)))

    filename = OUT_DIR / f"{i:03d}.md"
    filename.write_text(f"ŹRÓDŁO: {url}\nPOBRANO: {date.today()}\n\n{text}", encoding="utf-8")
    report.append([url, 200, filename.name, len(text), "; ".join(notes) or "OK"])

with open("data/raport.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["url", "status", "plik", "znaki", "uwagi"])
    writer.writerows(report)

print("\nGotowe! Teksty w data/raw/, raport w data/raport.csv")
