# Laboratorium 6: Dodawanie danych przez API i fetch()

Projekt zrealizowany w ramach przedmiotu Programowanie internetowe na Akademii im. Jakuba z Paradyża.

Rozbudowa aplikacji katalogu gier o asynchroniczne dodawanie nowych rekordów do bazy danych przez formularz HTML, żądanie HTTP POST w formacie JSON (JavaScript `fetch()`), walidację po stronie Django oraz obsługę ochrony CSRF bez przeładowywania strony.

## Struktura projektu

```text
Lab6/
├── manage.py
├── Lab6/                      # konfiguracja projektu (settings, urls, wsgi)
└── games/                     # aplikacja Django
    ├── models.py              # model Game z walidacją i ograniczeniem unikalności
    ├── views.py               # widoki API (GET pobieranie/ORM oraz POST dodawanie)
    ├── admin.py               # panel administracyjny
    ├── urls.py                # routing (m.in. /api/gry/dodaj/)
    ├── tests.py               # 12 testów jednostkowych (w tym walidacja, CSRF i POST)
    ├── templates/games/       # szablon z formularzem (#item-form) i tokenem CSRF
    └── static/games/          # obsługa zdarzenia submit, walidacja i manipulacja DOM
```

## Formularz i obsługa CSRF

W szablonie `index.html`:
- Formularz `<form id="item-form">` zawiera pola modelu: tytuł, gatunek, platforma, status, rok premiery, ocena, cena, wydawca, opis oraz flagi dostępności i wsparcia SteamOS.
- Formularz zawiera znacznik `{% csrf_token %}`.
- Skrypt w `app.js` przechwytuje zdarzenie `submit`, blokuje przeładowanie strony (`event.preventDefault()`), odczytuje token z pola `[name=csrfmiddlewaretoken]` i przekazuje go w nagłówku `X-CSRFToken`.

## Widok Django obsługujący POST (`api_game_add`)

Endpoint dostępny pod adresami:
- `/api/gry/dodaj/`
- `/api/obiekty/dodaj/`

Cechy widoku:
1. Wymuszenie metody POST za pomocą dekoratora `@require_POST`.
2. Ochrona CSRF – żądania bez prawidłowego tokenu są odrzucane kodem `403 Forbidden`.
3. Odczyt i dekodowanie JSON z `request.body`.
4. Pełna walidacja danych: obecność pól wymaganych (`title`, `genre`, `release_year`, `rating`), zakresy liczbowe (rok 1950–2100, ocena 1–10, cena >= 0), unikalność tytułu i platformy.
5. Zapis rekordu do bazy za pomocą Django ORM: `Game.objects.create(...)`.
6. Zwrócenie odpowiedzi `JsonResponse({"ok": True, ...}, status=201)` lub `status=400` przy błędzie walidacji.

## Asynchroniczny frontend (`fetch`)

W pliku `static/games/js/app.js`:
- Wysłanie danych metodą `POST` z nagłówkami `Content-Type: application/json` oraz `X-CSRFToken`.
- Obsługa odpowiedzi: weryfikacja `response.ok` i parsowanie JSON.
- W przypadku błędu: wyświetlenie komunikatu w elemencie `#form-message`.
- W przypadku sukcesu: wyświetlenie zielonego komunikatu, wyczyszczenie formularza (`form.reset()`) oraz natychmiastowe odświeżenie listy gier w tle (`loadGames()`) bez przeładowania strony.
- Bezpieczna manipulacja DOM za pomocą `textContent` (ochrona przed atakami XSS).

## Uruchomienie lokalne i testy

1. Migracje bazy danych:
   ```bash
   python manage.py migrate
   ```
2. Dane startowe:
   ```bash
   python manage.py seed_data
   ```
3. Uruchomienie testów (12 testów):
   ```bash
   python manage.py test
   ```
4. Uruchomienie serwera:
   ```bash
   python manage.py runserver
   ```
   Adres strony: `http://127.0.0.1:8000/`

## Panel administracyjny

- Adres: `http://127.0.0.1:8000/admin/`
- Login: `Hubert`
- Hasło: `32037`
