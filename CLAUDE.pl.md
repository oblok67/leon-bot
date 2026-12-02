# CLAUDE.pl.md — WERSJA POLSKA

> Instrukcje dla Claude Code dotyczące tego repozytorium. Rosyjska wersja tego samego tekstu — `CLAUDE.ru.md`.
> Claude Code automatycznie wczytuje wersję rosyjską (przez `CLAUDE.md`). Zmieniając coś tutaj, popraw też `CLAUDE.ru.md`.

# Leon — RAG-bot ALK (backend)

## Projekt
- Projekt studencki z AI, Akademia Leona Koźmińskiego (Warszawa). Zespół „BOT Leon”, 5 osób.
- Leon to chatbot dla kandydatów: odpowiada na typowe pytania o rekrutację.
- Role: Radomir — backend (to repozytorium), jedna osoba — frontend, jedna osoba — weryfikacja pytań i odpowiedzi.
- **Termin oddania: 5 grudnia 2026.** Na obronie wystarczy pokazać, że wszystko działa.
- Kryterium sukcesu z Karty Projektu: poprawne odpowiedzi na 50 pytań testowych z `pytania.txt`.
- Budżet zerowy: tylko darmowe usługi.

## Zakres (ustalone)
- Tylko rekrutacja na **polskojęzyczne studia I stopnia**.
- Bot **zawsze odpowiada po polsku**, niezależnie od języka pytania.
- Programy angielskie (`bachelor-*`), II stopień, studia podyplomowe i MBA nie wchodzą w zakres. Odcina je lista `SKIP` w `crawl.py`.
- Onboarding pierwszorocznych nie wchodzi w zakres.
- Odłożone na później: pamięć rozmowy i kierowanie „nie wiem” do konkretnych działów. Na razie wszystko kierujemy do dziekanatu.

## Środowisko
- iMac 27" Late 2015 (Intel), **macOS 12.7.6 Monterey**. Aplikacja Claude dla Maca nie działa na tym systemie.
- **Python 3.12** z python.org, środowisko wirtualne `.venv/` w katalogu głównym repozytorium (`source .venv/bin/activate`). Python 3.14 się nie nadał: biblioteki nie mają dla niego gotowych paczek na tego Maca.
- Biblioteki instalujemy przez `pip install --prefer-binary ...`: najnowsza `cryptography` jest zbudowana tylko pod nowe macOS. `requirements.txt` zawiera tylko to, czego potrzebuje API w chmurze.
- Zależności: `google-genai`, `python-dotenv`, `numpy`, `requests`, `lxml`, `trafilatura`, `pypdf`, `fastapi`, `uvicorn` (dla `api.py`).
- Klucz Gemini jest w `.env` (`GEMINI_API_KEY`). Wczytuje go `load_dotenv()`, a `genai.Client()` bierze go ze zmiennych środowiskowych. Pierwszy klucz wyciekł na czacie i został wymieniony, dlatego zawartości `.env` nigdy nie wyświetlamy.
- Wszystkie skrypty używają ścieżek względnych (`data/...`, `urls.txt`, `pytania.txt`), więc trzeba je uruchamiać z katalogu głównego repozytorium.

## Stos technologiczny i dlaczego
- **Gemini API, darmowy plan**: generowanie odpowiedzi i embeddingi u jednego dostawcy.
- Modele odpowiedzi — lista `CHAT_MODELS` w `bot.py` z automatycznym przełączaniem: `gemini-3.6-flash` (stabilny, jest pierwszy), potem 3.8, 3.7 i 3.5 flash, a na końcu zapasowe `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite`, `gemma-4-31b-it`, `gemma-4-26b-a4b-it`. Dzienny limit liczy się osobno dla każdego modelu, więc zapasowe ratują sytuację, gdy limity flash się wyczerpią. Modele 3.8 i 3.7 często zwracają 503 (przeciążenie), a `gemini-2.5-flash` i `gemini-2.5-flash-lite` są zamknięte dla nowych użytkowników.
- Embeddingi: `gemini-embedding-001`, zapasowy — `gemini-embedding-2`.
- Zbieranie danych: `requests` + `trafilatura` dla HTML, `pypdf` dla PDF. Zrezygnowaliśmy z Crawl4AI, bo nie instaluje się na tym Macu; Docling się nie nadaje, bo PyTorch nie wychodzi już na Intel Maca.
- Baza wektorowa: zwykły `numpy` i pliki, bez ChromaDB. Około 210 fragmentów — to wystarczy i nie ma się co zepsuć.
- API dla frontendu — `api.py` (FastAPI + uvicorn): `GET /` → `{"status": "ok"}`, `POST /chat` z `{"question": str}` (1–500 znaków, w przeciwnym razie 422) → `{"answer", "sources"}`. CORS otwarty dla wszystkich. Lokalnie: `uvicorn api:app --reload`, dokumentacja pod `/docs`.
- **Bot w chmurze: https://leon-bot-cqp3.onrender.com** (wdrożony 2 grudnia 2026 z GitHuba `oblok67/leon-bot`, gałąź main; po `git push` Render sam przebudowuje). Odpowiedź może trwać do 1–3 min, jeśli modele flash wyczerpały limit.
- Hosting do demo: **Render.com** (darmowy web service z Dockera, usypia po 15 min bez zapytań, budzi się ok. 1 min). Hugging Face odpadł: Docker-Spaces na darmowym cpu-basic wymagają teraz PRO (sprawdzone 2 grudnia 2026). Dla chmury są `Dockerfile` (port z `$PORT`, w przeciwnym razie 7860), `requirements.txt` (tylko zależności API), `.gitignore`/`.dockerignore` (bez `.env` i `.venv`). `data/index.json` i `data/vectors.npy` muszą trafić do repozytorium.

## Potok (uruchamiać po kolei)

```bash
python crawl.py           # przejście po kozminski.edu.pl → urls.txt (w urls.txt 21 adresów, jeden wyłączony przez #; filtry KEYWORDS/SKIP, MAX_PAGES=150)
python scrape.py          # urls.txt → data/raw/NNN.md + raport data/raport.csv
python build_index.py     # data/raw/*.md → fragmenty ~1200 znaków → data/index.json + data/vectors.npy
python check_questions.py # zgrubne sprawdzenie pokrycia 50 pytań (tylko wyszukiwanie) → data/pokrycie.csv
python bot.py             # czat w konsoli (wyjście: "koniec")
python test_bot.py        # przebieg 50 pytań przez answer() → data/odpowiedzi_bota.csv
```

Skrypty pomocnicze: `list_models.py` pokazuje dostępne modele Gemini, `test_gemini.py` sprawdza, czy modele czatu odpowiadają.

Jedno pytanie bez czatu: `python -c "from bot import answer; print(answer('Jakie dokumenty są wymagane?'))"`

## Jak działa kod (rzeczy nieoczywiste)
- **`common.py`** tworzy wspólny `client` i funkcję `embed(texts, task, models)`. Wysyła teksty paczkami po 50. Przy 429/503 ponawia do 5 razy z przerwą 30 s, przy 400/404 przechodzi do następnego modelu. Zwraca `(znormalizowaną tablicę float32, nazwę użytego modelu)`.
- **Jeden model embeddingów dla bazy i pytań.** `build_index.py` zapisuje faktycznie użyty model w `index.json["model"]`. `bot.py` i `check_questions.py` kodują pytania tylko nim (`models=[index["model"]]`), inaczej liczby podobieństwa są nieporównywalne. Jeśli zmieniasz `EMBED_MODELS`, indeks trzeba przebudować.
- **Format `data/raw/NNN.md`:** linia 1 — `ŹRÓDŁO: <url>`, linia 2 — `POBRANO: <data>`, linia 3 pusta, dalej tekst. `build_index.py` bierze źródło z linii 1, a tekst od trzeciej linii. Fragmenty krótsze niż 50 znaków i dokładne duplikaty (menu, stopki) są odrzucane.
- **`crawl.py`** normalizuje adresy (bez duplikatów www/http, bez `?` i `#`). W plikach PDF nie szuka linków.
- **`scrape.py`** przed zbieraniem usuwa stare `data/raw/*.md`. Odszyfrowuje adresy e-mail, które Cloudflare ukrywa jako `data-cfemail`. Oznacza strony w `raport.csv` jako `MAŁO TEKSTU` (<300 znaków) lub `STARE LATA` (stare lata akademickie bez 2026/2027). Po tych oznaczeniach szuka się pustych i nieaktualnych źródeł.
- **`bot.py` / `answer()`:**
  - Bierze `TOP_K=5` najbliższych fragmentów, pomijając prawie identyczne (podobieństwo ≥ `DUP_LIMIT=0.9`: ten sam blok o rekrutacji powtarza się na wszystkich stronach kierunków).
  - Przechodzi przez `CHAT_MODELS` przy temperature 0.2. Czeka na jeden model nie dłużej niż `TIMEOUT=15` s (przeciążone flash milczą do 2 min przed 503). Model z błędem jest pomijany przez `COOLDOWN=600` s (słownik `bad_until` w pamięci procesu), więc w chmurze wolne jest tylko pierwsze pytanie po awarii. Jeśli wszystkie zwróciły błąd, czeka `PAUSE=30` s i ponawia, łącznie `ROUNDS=3` rundy, potem zwraca `TECH_ERROR`.
  - Prompt systemowy wymaga odpowiadania tylko na podstawie fragmentów, po polsku, bez wymyślania liczb i telefonów. W odpowiednich przypadkach model zwraca dosłownie `FALLBACK` lub `OFF_TOPIC`.
  - Kod szuka tych napisów w odpowiedzi, żeby ukryć źródła. Dlatego prompt i sprawdzanie zmieniamy tylko razem.
  - Źródła — unikalne URL-e trzech najlepszych fragmentów. Zwraca `{"answer": str, "sources": [url, ...]}`.
- `bot.py` wczytuje indeks przy imporcie, więc bez `data/index.json` i `data/vectors.npy` nie da się go zaimportować (dotyczy to też `api.py`).
- **`test_bot.py`:**
  - Kontynuuje od miejsca przerwania: liczy rekordy CSV (nie linie pliku, odpowiedzi są wielolinijkowe) w `data/odpowiedzi_bota.csv`. Żeby zacząć od nowa, usuń ten plik.
  - Przy `TECH_ERROR` nic nie zapisuje i się zatrzymuje, żeby po ponownym uruchomieniu pytanie zostało zadane jeszcze raz.
  - Błąd 429 „exceeded your current quota”, który nie mija po przerwach, oznacza wyczerpanie limitu **dziennego**. Resetuje się o północy czasu pacyficznego, czyli ok. 9:00 czasu warszawskiego.
  - Między pytaniami przerwa 10 s z powodu limitów.
  - Ostatnią kolumnę „ocena” (OK/BŁĄD) wypełnia człowiek ręcznie.

## Co działa
- Zbieranie i indeksowanie 20 stron ALK, m.in. faq-rekrutacja, co-obejmuje-czesne, stypendia, kontakt i wszystkie polskie kierunki.
- Bot odpowiada na podstawie bazy po polsku, ze źródłami.
- Odmawia przy tematach spoza ALK (sprawdzone na przepisie na kebaba).
- Przełącza się na inny model przy 503.

## Do zrobienia
- Pełny przebieg 50 pytań wykonany 2 grudnia 2026 (#11–50 odpowiedziały zapasowe modele lite/gemma, bo limit flash się wyczerpał). Osoba od pytań musi wpisać OK/BŁĄD → końcowy wynik „X/50”.
- Załatać dziury w bazie na podstawie testu. Na pewno brakuje strony kierunku „prawo sztucznej inteligencji” (pytanie #30). Pod znakiem zapytania: tłumaczenie przysięgłe (#39), umowa elektroniczna (#16), harmonogram wyników (#18). Strona `financial-management` jest wyłączona w `urls.txt`: dotyczy 2025/2026 i myliła bota z programem angielskim. Żeby dodać stronę: dopisać URL do `urls.txt`, potem `scrape.py` → `build_index.py`.
- Przekazać format API frontendowcowi.
- Próba generalna z frontendem na adresie w chmurze.
- Pytanie #50 (telefon): numer powinien być w bazie. Sprawdzić, czy bot bierze go ze źródła, a nie wymyśla.

## Znane problemy
- Darmowy plan: 429 (limit na minutę) i 503 (przeciążenie). W testach potrzebne przerwy ok. 10 s między zapytaniami.
- Liczba podobieństwa z `check_questions.py` to zgrubna wskazówka: pytania-pułapki dostają ok. 0.6–0.7, ale normalne pytania też. Prawdziwy test to odpowiedzi bota.
- Bot pisze w Markdownie (`**pogrubienie**`), frontend musi go wyświetlać.
- Odmowa „nie wiem” kieruje do dziekanatu, choć dla kandydatów logiczniejsze jest Biuro Rekrutacji. Można zmienić w `FALLBACK`.

## Konwencje kodu
- **W kodzie nic po rosyjsku.** Komentarze, docstringi, print, prompty, nagłówki CSV — tylko po polsku (terminy techniczne mogą być po angielsku): zespół i frontendowiec to Polacy i nie znają rosyjskiego. 2 grudnia 2026 wszystkie komentarze przetłumaczono z rosyjskiego.
- Kod jest celowo prosty, w formie skryptów. Nie wprowadzać pakietów, klas ani frameworków bez prośby.

## Jak pracować z użytkownikiem (Radomir)
- Użytkownik to zupełny początkujący w backendzie, chce rozumieć podstawowe procesy.
- Trzeba oszczędzać tokeny (subskrypcja jest ograniczona), ale nie kosztem jakości: termin oddania 5 grudnia.
- **Edytować pliki samodzielnie** (narzędziem Edit), a nie wklejać kod do czatu do skopiowania. W odpowiedzi pisać krótko: który plik zmieniono, co i po co. Kod do czatu wklejać tylko na prośbę użytkownika.
- Po edycji sprawdzać, czy kod działa, najtańszym sposobem: `python -m py_compile <plik>` albo jedno pytanie przez `answer()`. Bez potrzeby nie uruchamiać skryptów, które zużywają limit Gemini i nadpisują `data/` (`crawl.py`, `scrape.py`, `build_index.py`, `test_bot.py`), a najpierw pytać.
- Polecenia terminala podawać po jednym; tłumaczyć krótko i prostym językiem, po rosyjsku.
