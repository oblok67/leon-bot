# Leon — chatbot rekrutacyjny ALK (backend)

Leon odpowiada kandydatom na typowe pytania o rekrutację na **polskojęzyczne studia I stopnia** w Akademii Leona Koźmińskiego. Odpowiada zawsze po polsku i tylko na podstawie treści ze strony kozminski.edu.pl, a przy każdej odpowiedzi podaje linki do źródeł.

Projekt zespołu „BOT Leon”. Termin oddania: **5 grudnia 2026**.

## Jak to działa (w skrócie)

1. Skrypty pobierają ok. 20 stron ALK o rekrutacji (FAQ, czesne, stypendia, kontakt, kierunki).
2. Tekst jest dzielony na fragmenty (~1200 znaków), a każdy fragment zamieniany na wektor (embedding Gemini).
3. Gdy przychodzi pytanie, bot szuka 5 najbardziej pasujących fragmentów i przekazuje je modelowi Gemini razem z pytaniem.
4. Model pisze odpowiedź **tylko na podstawie tych fragmentów**. Jeśli ich brakuje, mówi, że nie wie, i kieruje do dziekanatu. Na pytania spoza tematu ALK odmawia.

Takie podejście nazywa się RAG (Retrieval-Augmented Generation). Wszystko działa na darmowym planie Gemini API.

## Dla frontendu: API

**Adres w chmurze:** https://leon-bot-cqp3.onrender.com

| Zapytanie | Odpowiedź |
|---|---|
| `GET /` | `{"status": "ok"}` — sprawdzenie, czy serwer działa |
| `POST /chat` z JSON `{"question": "..."}` | `{"answer": "...", "sources": ["https://...", ...]}` |

- `question`: od 1 do 500 znaków, w przeciwnym razie błąd **422**.
- `answer` jest w **Markdownie** (np. `**pogrubienie**`, listy). Frontend powinien go renderować.
- `sources` może być pustą listą (gdy bot nie zna odpowiedzi albo pytanie jest spoza tematu).
- CORS jest otwarty, można wołać API prosto z przeglądarki.
- Interaktywna dokumentacja: https://leon-bot-cqp3.onrender.com/docs

Przykład:

```js
const res = await fetch("https://leon-bot-cqp3.onrender.com/chat", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ question: "Jakie dokumenty są wymagane?" }),
});
const { answer, sources } = await res.json();
```

**Uwaga na czas odpowiedzi:**
- Darmowy serwer Render usypia po 15 min bez ruchu. Pierwsze zapytanie po przerwie budzi go ok. 1 minuty.
- Gdy wyczerpie się limit szybkich modeli Gemini, odpowiedź może trwać 1–3 minuty. Warto pokazać w interfejsie „Leon pisze…” i nie ustawiać krótkiego timeoutu.
- Przed prezentacją dobrze jest „obudzić” serwer, otwierając adres w przeglądarce.

## Dla osoby sprawdzającej odpowiedzi

- 50 pytań testowych jest w `pytania.txt`.
- Odpowiedzi bota są w `data/odpowiedzi_bota.csv`. W ostatniej kolumnie **„ocena”** trzeba wpisać `OK` albo `BŁĄD`. Z tego wyjdzie końcowy wynik „X/50” (kryterium sukcesu z Karty Projektu).
- Jeśli odpowiedź jest zła, bo na stronie ALK brakuje informacji, warto zapisać, jakiej strony brakuje. Można ją dodać do bazy.

## Pliki

| Plik | Co robi |
|---|---|
| `crawl.py` | przechodzi po kozminski.edu.pl i zapisuje adresy stron o rekrutacji do `urls.txt` |
| `scrape.py` | pobiera tekst stron z `urls.txt` do `data/raw/`, raport w `data/raport.csv` |
| `build_index.py` | dzieli tekst na fragmenty i liczy embeddingi → `data/index.json`, `data/vectors.npy` |
| `check_questions.py` | zgrubnie sprawdza, czy baza pokrywa 50 pytań → `data/pokrycie.csv` |
| `bot.py` | serce bota: funkcja `answer()` i czat w konsoli |
| `api.py` | serwer API (FastAPI) dla frontendu |
| `test_bot.py` | zadaje botowi 50 pytań → `data/odpowiedzi_bota.csv` |
| `common.py` | wspólne rzeczy: klient Gemini i liczenie embeddingów |
| `list_models.py`, `test_gemini.py` | pomocnicze: lista modeli Gemini i test, czy odpowiadają |
| `Dockerfile`, `requirements.txt` | uruchomienie w chmurze (Render) |
| `CLAUDE.md`, `CLAUDE.pl.md`, `CLAUDE.ru.md` | instrukcje dla asystenta AI (Claude Code) |

## Uruchomienie lokalne

Potrzebny Python 3.12 i własny klucz Gemini API (darmowy, z Google AI Studio).

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install --prefer-binary google-genai python-dotenv numpy requests lxml trafilatura pypdf fastapi uvicorn
echo "GEMINI_API_KEY=twój_klucz" > .env      # plik .env nie trafia do repozytorium
```

Potem, z katalogu głównego repozytorium:

```bash
python bot.py                 # czat w konsoli (wyjście: "koniec")
uvicorn api:app --reload      # API lokalnie: http://127.0.0.1:8000/docs
```

Gotowa baza (`data/index.json`, `data/vectors.npy`) jest już w repozytorium, więc nie trzeba niczego pobierać od nowa.

## Jak dodać stronę do bazy

1. Dopisać adres strony do `urls.txt` (linia zaczynająca się od `#` jest wyłączona).
2. `python scrape.py`
3. `python build_index.py`
4. `git push` — Render sam przebuduje bota w chmurze.

## Ograniczenia

- Zakres: tylko polskie studia I stopnia. Programy angielskie, II stopień, podyplomowe i MBA są celowo pominięte.
- Bot nie pamięta poprzednich pytań w rozmowie — każde pytanie jest osobne.
- Darmowy plan Gemini ma limity na minutę i na dzień. Dzienny limit resetuje się ok. 9:00 czasu warszawskiego.
