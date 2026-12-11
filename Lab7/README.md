# Lab 7 - Bezpieczeństwo aplikacji Django: XSS, CSRF i CORS

Rozbudowa projektu z Laboratorium 6 o weryfikację i konfigurację bezpieczeństwa:

- **XSS:** automatyczne escapowanie w szablonach Django (bez `|safe`) oraz bezpieczne wstawianie tekstu w `app.js` przez `textContent` (zamiast `innerHTML`).
- **CSRF:** aktywny `CsrfViewMiddleware`, token `{% csrf_token %}` w formularzu i nagłówek `X-CSRFToken` w `fetch()`.
- **CORS:** pakiet `django-cors-headers`, endpoint testowy `GET /api/cors-test/`, plik `test-cors.html` oraz ograniczenie `CORS_ALLOWED_ORIGINS` do `http://127.0.0.1:5500`.
- **Cookie sesyjne:** `SESSION_COOKIE_HTTPONLY = True`, `SESSION_COOKIE_SAMESITE = 'Lax'`, `SESSION_COOKIE_SECURE = not DEBUG`.

## Uruchomienie lokalne i testy

```bash
.venv/bin/python manage.py test games
.venv/bin/python manage.py runserver
```

Do testu CORS z innego originu uruchom w osobnym terminalu w katalogu `Lab7`:

```bash
python3 -m http.server 5500
```

Następnie otwórz `http://127.0.0.1:5500/test-cors.html`.
