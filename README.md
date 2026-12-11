# Laboratoria

Każdy projekt Django ma wydzieloną konfigurację projektu oraz osobne aplikacje:

- **Lab1** - Aplikacja Witaj (Django), aplikacja: `hello`
- **Lab2** - Strona Django (pliki statyczne/media), aplikacja: `static_demo`
- **Lab3** - Aplikacja Tasks / Zadania (Django), aplikacje: `frontend_demo`, `tasks`
- **Lab4** - Aplikacja - baza danych do gier, aplikacja: `games`
- **Lab5** - Rozbudowa modelu, migracje i operacje ORM, aplikacja: `games`
- **Lab6** - Dodawanie danych przez API i fetch(), aplikacja: `games`
- **Lab7** - Bezpieczeństwo aplikacji Django: XSS, CSRF i CORS, aplikacja: `games`

Struktura każdego projektu:

```text
LabN/
├── manage.py
├── LabN/          # settings.py, urls.py, asgi.py, wsgi.py
└── <aplikacja>/   # models.py, views.py, admin.py, urls.py, migrations/, templates/, static/
```
