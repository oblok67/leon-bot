from collections import deque
from urllib.parse import urljoin, urldefrag, urlparse
import lxml.html
import requests

START = [
    "https://www.kozminski.edu.pl/pl/rekrutacja",
    "https://www.kozminski.edu.pl/pl/oferta-edukacyjna/studia-i-stopnia",
    "https://www.kozminski.edu.pl/pl/stypendia-i-mozliwosci-finansowania",
    "https://www.kozminski.edu.pl/pl/o-uczelni/kontakt",
]
# Link bierzemy tylko wtedy, gdy adres zawiera choć jedno z tych słów
KEYWORDS = ["rekrutac", "studia-i-stopnia", "jednolite", "oplat", "czesne",
            "dokument", "stypend", "kontakt", "punkt", "kandydat", ".pdf"]
# ...i żadnego z tych (nie nasz temat)
SKIP = ["studia-ii-stopnia", "podyplomowe", "mba", "doktor", "2025old", "2026old",
        "bachelor", "sustainable-business"]
MAX_PAGES = 150
HEADERS = {"User-Agent": "Mozilla/5.0 (projekt studencki ALK)"}

seen = set(START)       # strony już odwiedzone, żeby nie chodzić w kółko
queue = deque(START)    # kolejka stron, które trzeba jeszcze otworzyć
found = []

while queue and len(found) < MAX_PAGES:
    url = queue.popleft()
    try:
        resp = requests.get(url, headers=HEADERS, timeout=20)
    except requests.RequestException:
        continue
    if resp.status_code != 200:
        continue
    found.append(url)
    print(f"[{len(found)}] {url}")

    if "html" not in resp.headers.get("Content-Type", ""):
        continue        # w PDF-ach nie szukamy linków

    doc = lxml.html.fromstring(resp.content)
    for href in doc.xpath("//a/@href"):              # wszystkie linki na stronie
        link = urldefrag(urljoin(url, href)).url.split("?")[0]
        p = urlparse(link)       # sprowadzamy adres do jednej postaci: https://www.kozminski.edu.pl/...
        link = "https://www." + p.netloc.lower().removeprefix("www.") + p.path.rstrip("/")
        low = link.lower()
        if ("kozminski.edu.pl" in low
                and ("/pl/" in low or low.endswith(".pdf"))
                and link not in seen
                and any(k in low for k in KEYWORDS)
                and not any(s in low for s in SKIP)):
            seen.add(link)
            queue.append(link)

with open("urls.txt", "w", encoding="utf-8") as f:
    f.write("# Zebrane automatycznie przez crawl.py\n" + "\n".join(found) + "\n")

print(f"\nZnaleziono {len(found)} stron. Zapisano do urls.txt")