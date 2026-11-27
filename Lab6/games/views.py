import json
from decimal import Decimal, InvalidOperation
from django.db.models import Avg, Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from .models import Game

SORT_OPTIONS = {
    "title": ("title",),
    "-title": ("-title",),
    "rating": ("rating", "title"),
    "-rating": ("-rating", "title"),
    "release_year": ("release_year", "title"),
    "-release_year": ("-release_year", "title"),
    "added_date": ("added_date",),
    "-added_date": ("-added_date",),
    "price": ("price",),
    "-price": ("-price",),
    "decksup": ("decksup",),
    "-decksup": ("-decksup",),
}
DEFAULT_SORT = "-release_year"


def serialize_game(game):
    return {
        "id": game.id,
        "title": game.title,
        "genre": game.genre,
        "platform": game.platform,
        "platform_display": game.get_platform_display(),
        "status": game.status,
        "status_display": game.get_status_display(),
        "developer": game.developer,
        "description": game.description,
        "release_year": game.release_year,
        "rating": game.rating,
        "available": game.available,
        "price": str(game.price),
        "decksup": game.decksup,
        "completion_date": (
            game.completion_date.strftime("%Y-%m-%d")
            if game.completion_date
            else None
        ),
        "added_date": game.added_date.strftime("%Y-%m-%d") if game.added_date else "",
    }


def index(request):
    genres = Game.objects.values_list("genre", flat=True).distinct().order_by("genre")
    total_games = Game.objects.count()
    return render(request, "games/index.html", {
        "genres": genres,
        "total_games": total_games,
        "statuses": Game.Status.choices,
        "platforms": Game.Platform.choices,
    })


def api_games(request):
    # 1. ORM: pobranie wszystkich rekordów z sortowaniem (order_by)
    sort_param = request.GET.get("sort") or DEFAULT_SORT
    if sort_param not in SORT_OPTIONS:
        sort_param = DEFAULT_SORT
    games = Game.objects.all().order_by(*SORT_OPTIONS[sort_param])

    # 2. ORM: filtrowanie w bazie danych (filter)
    available_param = (request.GET.get("available") or "").strip().lower()
    if available_param in ("true", "1", "yes", "tak"):
        games = games.filter(available=True)
    elif available_param in ("false", "0", "no", "nie"):
        games = games.filter(available=False)

    decksup_param = (request.GET.get("decksup") or request.GET.get("DeckSup") or "").strip().lower()
    if decksup_param in ("true", "1", "yes", "tak"):
        games = games.filter(decksup=True)
    elif decksup_param in ("false", "0", "no", "nie"):
        games = games.filter(decksup=False)

    genre_param = request.GET.get("genre")
    if genre_param:
        games = games.filter(genre__iexact=genre_param.strip())

    status_param = (request.GET.get("status") or "").strip().upper()
    if status_param:
        games = games.filter(status=status_param)

    platform_param = (request.GET.get("platform") or "").strip().upper()
    if platform_param:
        games = games.filter(platform=platform_param)

    min_rating_param = request.GET.get("min_rating")
    if min_rating_param:
        try:
            min_rating = int(min_rating_param)
        except ValueError:
            return JsonResponse(
                {"error": "Parametr min_rating musi być liczbą całkowitą."},
                status=400,
            )
        games = games.filter(rating__gte=min_rating)

    search_param = request.GET.get("search")
    if search_param:
        phrase = search_param.strip()
        games = games.filter(
            Q(title__icontains=phrase)
            | Q(description__icontains=phrase)
            | Q(developer__icontains=phrase)
        )

    total = games.count()

    # 3. ORM: ograniczenie liczby wyników ([:limit])
    limit_param = request.GET.get("limit")
    if limit_param:
        try:
            limit = int(limit_param)
        except ValueError:
            return JsonResponse(
                {"error": "Parametr limit musi być liczbą całkowitą."},
                status=400,
            )
        if limit > 0:
            games = games[:limit]

    items = [serialize_game(game) for game in games]

    return JsonResponse({
        "count": total,
        "returned": len(items),
        "sort": sort_param,
        "items": items,
    })


def api_game_detail(request, pk):
    # 3. ORM: pobranie pojedynczego rekordu po ID (get)
    game = get_object_or_404(Game, pk=pk)
    return JsonResponse(serialize_game(game))


def api_stats(request):
    # Dodatkowe ORM: agregacja (aggregate) oraz first()
    summary = Game.objects.aggregate(
        total=Count("id"),
        available=Count("id", filter=Q(available=True)),
        average_rating=Avg("rating"),
    )
    by_status = list(
        Game.objects.values("status")
        .annotate(count=Count("id"))
        .order_by("status")
    )
    top_rated = Game.objects.order_by("-rating", "title").first()
    latest_added = Game.objects.order_by("-added_date", "-id").first()

    average_rating = summary["average_rating"]

    return JsonResponse({
        "total": summary["total"],
        "available": summary["available"],
        "average_rating": round(float(average_rating), 2) if average_rating is not None else None,
        "by_status": by_status,
        "top_rated": serialize_game(top_rated) if top_rated else None,
        "latest_added": serialize_game(latest_added) if latest_added else None,
    })


# Lab 6 - POST: odbiera JSON z formularza, sprawdza dane i zapisuje grę do bazy
@require_POST
def api_game_add(request):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError, TypeError):
        return JsonResponse({"ok": False, "error": "Niepoprawny format danych JSON."}, status=400)

    title = str(data.get("title", "")).strip()
    if not title:
        return JsonResponse({"ok": False, "error": "Pole 'Tytuł' jest wymagane."}, status=400)
    if len(title) > 150:
        return JsonResponse({"ok": False, "error": "Tytuł nie może przekraczać 150 znaków."}, status=400)

    genre = str(data.get("genre", "")).strip()
    if not genre:
        return JsonResponse({"ok": False, "error": "Pole 'Gatunek' jest wymagane."}, status=400)
    if len(genre) > 50:
        return JsonResponse({"ok": False, "error": "Gatunek nie może przekraczać 50 znaków."}, status=400)

    release_year_raw = data.get("release_year")
    try:
        release_year = int(release_year_raw)
        if release_year < 1950 or release_year > 2100:
            raise ValueError()
    except (ValueError, TypeError):
        return JsonResponse({"ok": False, "error": "Rok premiery musi być liczbą całkowitą z zakresu 1950-2100."}, status=400)

    rating_raw = data.get("rating")
    try:
        rating = int(rating_raw)
        if rating < 1 or rating > 10:
            raise ValueError()
    except (ValueError, TypeError):
        return JsonResponse({"ok": False, "error": "Ocena musi być liczbą całkowitą od 1 do 10."}, status=400)

    description = str(data.get("description", "")).strip()

    price_raw = data.get("price", "0.00")
    if price_raw in (None, ""):
        price_raw = "0.00"
    try:
        price = Decimal(str(price_raw))
        if price < 0 or price > Decimal("9999.99"):
            raise ValueError()
    except (InvalidOperation, ValueError, TypeError):
        return JsonResponse({"ok": False, "error": "Cena musi być poprawną liczbą dodatnią (maks. 9999.99 zł)."}, status=400)

    platform = str(data.get("platform", Game.Platform.PC)).strip()
    valid_platforms = [c[0] for c in Game.Platform.choices]
    if platform not in valid_platforms:
        platform = Game.Platform.PC

    status = str(data.get("status", Game.Status.OWNED)).strip()
    valid_statuses = [c[0] for c in Game.Status.choices]
    if status not in valid_statuses:
        status = Game.Status.OWNED

    developer = str(data.get("developer", "")).strip()[:100]

    available_val = data.get("available", True)
    if isinstance(available_val, str):
        available = available_val.lower() in ("true", "1", "yes", "tak", "on")
    else:
        available = bool(available_val)

    decksup_val = data.get("decksup", False)
    if isinstance(decksup_val, str):
        decksup = decksup_val.lower() in ("true", "1", "yes", "tak", "on")
    else:
        decksup = bool(decksup_val)

    if Game.objects.filter(title__iexact=title, platform=platform).exists():
        return JsonResponse({
            "ok": False,
            "error": f"Gra '{title}' na platformę {platform} już istnieje w katalogu."
        }, status=400)

    game = Game.objects.create(
        title=title,
        genre=genre,
        description=description,
        release_year=release_year,
        rating=rating,
        available=available,
        price=price,
        decksup=decksup,
        platform=platform,
        status=status,
        developer=developer,
    )

    return JsonResponse({
        "ok": True,
        "id": game.id,
        "title": game.title,
        "message": f"Gra '{game.title}' została pomyślnie dodana.",
        "item": serialize_game(game),
    }, status=201)
