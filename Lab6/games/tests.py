import json
from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from games.models import Game


class GameCatalogTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.game1 = Game.objects.create(
            title="Wiedźmin 3",
            genre="RPG",
            description="Biegasz z mieczem i szukasz Ciri",
            release_year=2015,
            rating=10,
            available=True,
            price=Decimal("99.99"),
            decksup=True,
            platform=Game.Platform.PC,
        )
        self.game2 = Game.objects.create(
            title="Hades",
            genre="Roguelike",
            description="Uciekanie z podziemi i umieranie",
            release_year=2020,
            rating=9,
            available=False,
            price=Decimal("89.99"),
            decksup=False,
            platform=Game.Platform.PC,
        )

    def test_model_str(self):
        self.assertEqual(str(self.game1), "Wiedźmin 3 (2015, PC)")

    def test_model_fields(self):
        self.assertEqual(self.game1.title, "Wiedźmin 3")
        self.assertEqual(self.game1.genre, "RPG")
        self.assertTrue(self.game1.available)
        self.assertFalse(self.game2.available)
        self.assertEqual(self.game1.price, Decimal("99.99"))
        self.assertTrue(self.game1.decksup)
        self.assertFalse(self.game2.decksup)

    def test_home_page(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Katalog gier")
        self.assertContains(response, "id=\"item-form\"")

    def test_api_endpoint_returns_json(self):
        response = self.client.get(reverse('api_gry'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/json')
        data = response.json()
        self.assertIn('items', data)
        self.assertEqual(len(data['items']), 2)

    def test_api_filter_available(self):
        response = self.client.get(reverse('api_gry') + '?available=true')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data['items']), 1)
        self.assertEqual(data['items'][0]['title'], "Wiedźmin 3")

    # --- Testy Laboratorium 6 (Dodawanie danych przez API i fetch) ---

    def test_api_add_game_success(self):
        """Przypadek 1: Poprawne dane - rekord zostaje zapisany (status 201)."""
        payload = {
            "title": "Cyberpunk 2077",
            "genre": "RPG",
            "platform": "PC",
            "status": "COMPLETED",
            "release_year": 2020,
            "rating": 9,
            "price": "149.99",
            "developer": "CD Projekt Red",
            "description": "Futurystyczny Night City.",
            "available": True,
            "decksup": True,
        }
        response = self.client.post(
            reverse('api_gry_dodaj'),
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertTrue(data["ok"])
        self.assertEqual(data["title"], "Cyberpunk 2077")

        # Sprawdzenie czy rekord fizycznie istnieje w bazie przez ORM
        game = Game.objects.get(title="Cyberpunk 2077")
        self.assertEqual(game.genre, "RPG")
        self.assertEqual(game.release_year, 2020)
        self.assertEqual(game.price, Decimal("149.99"))
        self.assertTrue(game.decksup)

    def test_api_add_game_missing_required_field(self):
        """Przypadek 2: Brak wymaganego pola (tytułu) - backend zwraca błąd walidacji 400."""
        payload = {
            "genre": "Akcja",
            "release_year": 2023,
            "rating": 8,
        }
        response = self.client.post(
            reverse('api_gry_dodaj'),
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data["ok"])
        self.assertIn("Tytuł", data["error"])

    def test_api_add_game_invalid_json(self):
        """Przypadek 3a: Niepoprawny format JSON - status 400."""
        response = self.client.post(
            reverse('api_gry_dodaj'),
            data="to nie jest json",
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data["ok"])
        self.assertIn("JSON", data["error"])

    def test_api_add_game_invalid_rating_range(self):
        """Przypadek 3b: Błędne dane (ocena poza zakresem 1-10) - status 400."""
        payload = {
            "title": "Błędna Gra",
            "genre": "Symulator",
            "release_year": 2022,
            "rating": 99,  # Niedozwolone, max to 10
        }
        response = self.client.post(
            reverse('api_gry_dodaj'),
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data["ok"])
        self.assertIn("Ocena", data["error"])

    def test_api_add_game_csrf_protection(self):
        """Przypadek 4: Brak tokenu CSRF przy włączonej ochronie - Django odrzuca żądanie kodem 403."""
        csrf_client = Client(enforce_csrf_checks=True)
        payload = {
            "title": "Bez CSRF",
            "genre": "Indie",
            "release_year": 2024,
            "rating": 7,
        }
        response = csrf_client.post(
            reverse('api_gry_dodaj'),
            data=json.dumps(payload),
            content_type="application/json",
        )
        # Odrzucenie przez CsrfViewMiddleware
        self.assertEqual(response.status_code, 403)

    def test_api_add_game_method_not_allowed_for_get(self):
        """Wymuszenie metody POST (@require_POST) - GET zwraca 405."""
        response = self.client.get(reverse('api_gry_dodaj'))
        self.assertEqual(response.status_code, 405)

    def test_api_add_game_unique_constraint(self):
        """Unikalność pary (tytuł, platforma) zdefiniowana w Meta modelu Game."""
        payload = {
            "title": "Wiedźmin 3",  # Już istnieje w setUp na PC
            "platform": "PC",
            "genre": "RPG",
            "release_year": 2015,
            "rating": 10,
        }
        response = self.client.post(
            reverse('api_gry_dodaj'),
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data["ok"])
        self.assertIn("już istnieje", data["error"])
