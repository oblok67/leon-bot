# Leon – API dla frontendu

**Adres:** `https://leon-bot-cqp3.onrender.com`
Dokumentacja z możliwością testowania: `https://leon-bot-cqp3.onrender.com/docs`

## 1. Pytanie do bota: `POST /chat`

Zapytanie:
```json
{ "question": "Jakie dokumenty są wymagane?" }
```
`question` musi mieć od 1 do 500 znaków. Inaczej serwer zwraca błąd 422.

Odpowiedź:
```json
{
  "answer": "Tekst odpowiedzi (Markdown, np. **pogrubienie**, listy)",
  "sources": ["https://www.kozminski.edu.pl/...", "..."]
}
```

## 2. Sprawdzenie, czy serwer działa: `GET /`

Odpowiedź: `{"status": "ok"}`

## Przykład w JS

```js
const res = await fetch("https://leon-bot-cqp3.onrender.com/chat", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ question: tekst })
});
const data = await res.json(); // data.answer, data.sources
```

## Ważne

- **Markdown:** `answer` zawiera Markdown, więc trzeba go wyrenderować, np. biblioteką `marked`.
- **Usypianie serwera:** serwer jest na darmowym Renderze i zasypia po 15 minutach bez ruchu. Pierwsze zapytanie po przerwie trwa około minuty. Najlepiej wysłać `GET /` od razu przy otwarciu strony, żeby go obudzić.
- **Czas odpowiedzi:** zwykle kilka sekund. Gdy darmowe limity Gemini są wyczerpane, może to być nawet 1–3 minuty. Potrzebny jest wskaźnik „Leon pisze…”, a fetch nie może mieć krótkiego timeoutu.
- **Puste źródła:** `sources` może być pustą listą, gdy bot nie zna odpowiedzi albo pytanie nie dotyczy ALK. Wtedy nie pokazuj sekcji „Źródła”.
- **Błąd techniczny:** jeśli przyjdzie odpowiedź „Przepraszam, mam chwilowe problemy techniczne…”, wystarczy ją po prostu wyświetlić.
- **Język:** bot zawsze odpowiada po polsku.
- **CORS:** jest otwarty, więc możesz wołać API z dowolnej domeny, także z localhost.
