"""
Testy automatyczne endpointów HTTP GET oraz HTTP POST dla CineWave REST API.
Autor warstwy API: Piotr Misiak (127054)
"""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from fastapi.testclient import TestClient
import pytest

from app.main import app
from app.repositories.json_repository import JsonProductionRepository, JsonWatchlistRepository
from app.services.catalog_service import CatalogService, get_catalog_service


@pytest.fixture()
def test_client(tmp_path: Path) -> TestClient:
    """Tworzy izolowaną instancję klienta testowego z tymczasową bazą JSON."""
    prod_file = tmp_path / "test_productions.json"
    watch_file = tmp_path / "test_watchlist.json"
    isolated_service = CatalogService(
        production_repo=JsonProductionRepository(prod_file),
        watchlist_repo=JsonWatchlistRepository(watch_file),
    )
    app.dependency_overrides[get_catalog_service] = lambda: isolated_service
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


def test_health_check_returns_team_metadata(test_client: TestClient) -> None:
    response = test_client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "online"
    members = {m["album_id"]: m["name"] for m in body["team"]["members"]}
    assert members["93289"] == "Adam Muras"
    assert members["127054"] == "Piotr Misiak"


def test_get_productions_and_filtering(test_client: TestClient) -> None:
    all_res = test_client.get("/api/v1/productions")
    assert all_res.status_code == 200
    all_items = all_res.json()
    assert len(all_items) >= 14

    series_res = test_client.get("/api/v1/productions", params={"media_type": "series"})
    assert series_res.status_code == 200
    assert all(item["media_type"] == "series" for item in series_res.json())

    search_res = test_client.get("/api/v1/productions", params={"search": "1670"})
    assert search_res.status_code == 200
    assert any(item["id"] == "1670" for item in search_res.json())


def test_post_create_production_persists_to_catalog(test_client: TestClient) -> None:
    payload = {
        "title": "Wiedźmin: Zmora Wilka",
        "original_title": "The Witcher: Nightmare of the Wolf",
        "media_type": "movie",
        "year": 2021,
        "director": "Kwang Il Han",
        "duration": "1 godz. 23 min",
        "country": "USA / Korea Południowa",
        "age_rating": "16+",
        "genres": ["Animacja", "Fantasy", "Akcja"],
        "description": "Młody Vesemir ucieka od biedy i zostaje łowcą potworów za garść monet.",
        "cast": ["Theo James", "Lara Pulver", "Graham McTavish"],
        "initial_rating": 8.2,
    }
    create_res = test_client.post("/api/v1/productions", json=payload)
    assert create_res.status_code == 201
    created = create_res.json()
    assert created["id"] == "wiedzmin-zmora-wilka"
    assert created["rating"] == 8.2

    detail_res = test_client.get(f"/api/v1/productions/{created['id']}")
    assert detail_res.status_code == 200
    assert detail_res.json()["title"] == "Wiedźmin: Zmora Wilka"


def test_post_review_updates_average_rating(test_client: TestClient) -> None:
    before = test_client.get("/api/v1/productions/1670").json()
    review_payload = {
        "author": "Adam_Test",
        "rating": 10,
        "headline": "Rewelacyjna polska komedia!",
        "comment": "Dawno się tak nie uśmiałem na żadnym polskim serialu.",
        "has_spoiler": False,
    }
    post_res = test_client.post("/api/v1/productions/1670/reviews", json=review_payload)
    assert post_res.status_code == 201
    result = post_res.json()
    assert result["updated_votes_count"] == before["votes_count"] + 1
    assert result["updated_reviews_count"] == before["reviews_count"] + 1
    assert result["updated_rating"] >= before["rating"]


def test_post_watchlist_toggle(test_client: TestClient) -> None:
    toggle_add = test_client.post(
        "/api/v1/watchlist/toggle", json={"production_id": "oppenheimer"}
    )
    assert toggle_add.status_code == 200
    assert toggle_add.json()["action"] == "added"
    assert "oppenheimer" in toggle_add.json()["production_ids"]

    toggle_remove = test_client.post(
        "/api/v1/watchlist/toggle", json={"production_id": "oppenheimer"}
    )
    assert toggle_remove.status_code == 200
    assert toggle_remove.json()["action"] == "removed"


def test_concurrent_cold_start_initialization(tmp_path: Path) -> None:
    """Weryfikuje brak wyścigu wątków przy równoczesnym pierwszym dostępie do plików JSON."""
    prod_file = tmp_path / "cold_productions.json"
    watch_file = tmp_path / "cold_watchlist.json"

    def worker(_: int) -> int:
        repo = JsonProductionRepository(prod_file)
        _ = JsonWatchlistRepository(watch_file).get_ids()
        return len(repo.get_all())

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(worker, range(12)))

    assert all(count >= 14 for count in results)

