# Laboratorium 5: Modele, migracje i operacje ORM

Projekt zrealizowany w ramach przedmiotu Programowanie internetowe na Akademii im. Jakuba z Paradyża.

Rozbudowa aplikacji katalogu gier (Laboratorium 4) o nowe pola w modelu, migracje bazy danych, operacje Django ORM oraz nowe endpointy API i przyciski w interfejsie.

## Struktura projektu

```text
Lab5/
├── manage.py
├── Lab5/                      # konfiguracja projektu (settings, urls, wsgi)
└── games/                     # aplikacja Django
    ├── models.py              # model Game z nowymi polami
    ├── views.py               # operacje ORM i endpointy API
    ├── admin.py               # konfiguracja panelu admina
    ├── urls.py                # routing
    ├── tests.py               # testy jednostkowe
    ├── migrations/            # migracje bazy danych
    ├── templates/games/       # szablon HTML z przyciskami ORM
    └── static/games/          # style CSS i skrypt JS (fetch)
```

## Model danych (`Game`)

Model zawiera 11 pól reprezentujących dane gry:

- `title` (`CharField`) – Tytuł gry
- `genre` (`CharField`) – Gatunek
- `description` (`TextField`) – Opis gry
- `release_year` (`IntegerField`) – Rok wydania
- `rating` (`IntegerField`) – Ocena w skali 1-10
- `available` (`BooleanField`) – Dostępność w kolekcji
- `added_date` (`DateField`) – Data dodania
- **Nowe pola (Lab 5):**
  - `platform` (`CharField`) – Platforma (PC, PS, Xbox, Nintendo, Mobile)
  - `status` (`CharField`) – Status kolekcji
  - `price` (`DecimalField`) – Cena gry
  - `decksup` (`BooleanField`) – Wsparcie dla Steam Deck (SteamOS)

## Operacje Django ORM

Wszystkie operacje wykonywane są po stronie bazy danych w `games/views.py`:

- **Sortowanie:** `Game.objects.order_by('-price')` / `?sort=-price`
- **Filtrowanie:** `Game.objects.filter(decksup=True)` / `?decksup=true`
- **Limit wyników:** `games[:limit]` / `?limit=3`
- **Pojedynczy rekord:** `get_object_or_404(Game, pk=id)` / `/api/gry/<id>/`
- **Agregacja:** `Game.objects.aggregate(Avg('price'), Max('price'), Count('id'))` / `/api/statystyki/`

## Endpointy API

- `/api/gry/` – lista gier z filtrowaniem (`?sort=`, `?decksup=`, `?limit=`, `?genre=`)
- `/api/gry/<id>/` – szczegóły pojedynczej gry
- `/api/statystyki/` – statystyki (średnia cena, liczba gier, min/max)

## Uruchomienie lokalne

1. Migracje bazy danych:
   ```bash
   python manage.py migrate
   ```
2. Dane startowe:
   ```bash
   python manage.py seed_data
   ```
3. Testy (9 testów jednostkowych):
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
