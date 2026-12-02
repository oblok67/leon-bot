import csv
import time
from pathlib import Path

from bot import TECH_ERROR, answer

OUT = Path("data/odpowiedzi_bota.csv")
questions = [q.strip() for q in open("pytania.txt", encoding="utf-8") if q.strip()]

# Jeśli plik już istnieje, kontynuujemy od miejsca, w którym test się zatrzymał
done = 0
if OUT.exists():
    with open(OUT, encoding="utf-8-sig") as f:
        # Liczymy rekordy CSV, a nie linie pliku: odpowiedzi bywają wielolinijkowe
        done = max(0, sum(1 for _ in csv.reader(f)) - 1)      # rekordy minus nagłówek
    print(f"Kontynuuję od pytania {done + 1}")
else:
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerow(["nr", "pytanie", "odpowiedź Leona", "źródła", "ocena (OK / BŁĄD)"])

for i, question in enumerate(questions, 1):
    if i <= done:
        continue
    print(f"[{i}/{len(questions)}] {question}")
    result = answer(question)
    # Błędu technicznego nie zapisujemy: inaczej po ponownym uruchomieniu to pytanie zostałoby pominięte
    if result["answer"] == TECH_ERROR:
        print(f"\nGemini nie odpowiada (limit?). Zatrzymuję test na pytaniu {i}. "
              f"Uruchom ponownie później – test zacznie od tego pytania.")
        break
    # Zapisujemy każdą odpowiedź od razu, żeby nic nie stracić
    with open(OUT, "a", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerow([i, question, result["answer"], " | ".join(result["sources"]), ""])
    time.sleep(10)     # przerwa, żeby nie przekroczyć limitu zapytań na minutę
else:   # wykona się tylko wtedy, gdy pętla doszła do końca bez break
    print(f"\nGotowe! Odpowiedzi w {OUT}")