import json
from decimal import Decimal
from django.conf import settings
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

    def test_api_add_game_success(self):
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

        game = Game.objects.get(title="Cyberpunk 2077")
        self.assertEqual(game.genre, "RPG")
        self.assertEqual(game.release_year, 2020)
        self.assertEqual(game.price, Decimal("149.99"))
        self.assertTrue(game.decksup)

    def test_api_add_game_missing_required_field(self):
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
        payload = {
            "title": "Błędna Gra",
            "genre": "Symulator",
            "release_year": 2022,
            "rating": 99,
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
        self.assertEqual(response.status_code, 403)

    def test_api_add_game_method_not_allowed_for_get(self):
        response = self.client.get(reverse('api_gry_dodaj'))
        self.assertEqual(response.status_code, 405)

    def test_api_add_game_unique_constraint(self):
        payload = {
            "title": "Wiedźmin 3",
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

    # /////////////////////////////
    def test_xss_escaped_in_template(self):
        xss = "<script>alert('XSS')</script>"
        Game.objects.create(
            title="Test XSS",
            genre=xss,
            description=xss,
            release_year=2025,
            rating=8,
            platform=Game.Platform.PC,
        )
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, xss)
        self.assertContains(response, "&lt;script&gt;alert(&#x27;XSS&#x27;)&lt;/script&gt;")

    def test_cors_allowed_origin(self):
        response = self.client.get(
            reverse('api_cors_test'),
            HTTP_ORIGIN="http://127.0.0.1:5500",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Access-Control-Allow-Origin"], "http://127.0.0.1:5500")
        self.assertEqual(response.json(), {"message": "Odpowiedz z Django", "status": "ok"})

    def test_cors_disallowed_origin(self):
        response = self.client.get(
            reverse('api_cors_test'),
            HTTP_ORIGIN="http://127.0.0.1:9999",
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("Access-Control-Allow-Origin", response)

    def test_security_settings_configured(self):
        self.assertIn("django.middleware.csrf.CsrfViewMiddleware", settings.MIDDLEWARE)
        self.assertIn("corsheaders.middleware.CorsMiddleware", settings.MIDDLEWARE)
        self.assertTrue(settings.SESSION_COOKIE_HTTPONLY)
        self.assertEqual(settings.SESSION_COOKIE_SAMESITE, "Lax")
    # /////////////////////////////
