import csv
import json

import numpy as np

from common import embed

index = json.load(open("data/index.json", encoding="utf-8"))
chunks = index["chunks"]
vectors = np.load("data/vectors.npy")
questions = [q.strip() for q in open("pytania.txt", encoding="utf-8") if q.strip()]

# Pytania kodujemy tym samym modelem co bazę, inaczej liczby nie są porównywalne
q_vectors, _ = embed(questions, "RETRIEVAL_QUERY", models=[index["model"]])
scores = q_vectors @ vectors.T     # podobieństwo każdego pytania do każdego fragmentu (im bliżej 1, tym lepiej)

rows = []
for i, question in enumerate(questions):
    best = int(np.argmax(scores[i]))
    rows.append([i + 1, question, round(float(scores[i][best]), 3),
                 chunks[best]["source"], chunks[best]["text"][:200].replace("\n", " ")])

with open("data/pokrycie.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["nr", "pytanie", "podobieństwo", "źródło", "fragment"])
    writer.writerows(rows)

print("\nNajsłabiej pokryte pytania (tu prawdopodobnie brakuje danych):")
for row in sorted(rows, key=lambda r: r[2])[:12]:
    print(f"  {row[2]:.3f}  #{row[0]} {row[1]}")
print("\nPełny wynik: data/pokrycie.csv")
