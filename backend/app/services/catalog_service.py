"""
Serwis logiki katalogu filmów i seriali, wyszukiwania, rankingów TOP oraz listy obserwowanych.
Oddziela kontrolery HTTP (FastAPI) od warstwy danych (Repository).
"""

import threading
from typing import Literal, Optional

from app.core.config import settings
from app.models.production import (
    MediaType,
    PlatformStats,
    Production,
    ProductionCreate,
    ProductionSummary,
)
from app.models.review import Review, ReviewCreate
from app.models.watchlist import WatchlistResponse
from app.repositories.base import IProductionRepository, IWatchlistRepository
from app.repositories.json_repository import JsonProductionRepository, JsonWatchlistRepository


SortOption = Literal["rating_desc", "popularity_desc", "year_desc", "title_asc"]


class CatalogService:
    """Główny serwis operacji na katalogu filmowo-serialowym."""

    def __init__(
        self,
        production_repo: IProductionRepository,
        watchlist_repo: IWatchlistRepository,
    ) -> None:
        self._production_repo = production_repo
        self._watchlist_repo = watchlist_repo

    @staticmethod
    def _to_summary(production: Production) -> ProductionSummary:
        return ProductionSummary.model_validate(production.model_dump())

    def list_productions(
        self,
        media_type: Optional[MediaType] = None,
        genre: Optional[str] = None,
        search: Optional[str] = None,
        min_rating: Optional[float] = None,
        featured_only: bool = False,
        watchlist_only: bool = False,
        sort_by: SortOption = "rating_desc",
        user_id: Optional[str] = None,
    ) -> list[ProductionSummary]:
        items = self._production_repo.get_all()

        if watchlist_only:
            watchlist_ids = set(self._watchlist_repo.get_ids(user_id=user_id))
            items = [p for p in items if p.id in watchlist_ids]

        if media_type:
            items = [p for p in items if p.media_type == media_type]

        if genre and genre.strip().lower() not in {"all", "wszystkie"}:
            target_genre = genre.strip().lower()
            items = [
                p for p in items if any(g.lower() == target_genre for g in p.genres)
            ]

        if featured_only:
            items = [p for p in items if p.featured]

        if min_rating is not None:
            items = [p for p in items if p.rating >= min_rating]

        if search and search.strip():
            query = search.strip().lower()
            items = [
                p
                for p in items
                if query in p.title.lower()
                or query in p.original_title.lower()
                or query in p.director.lower()
                or any(query in actor.lower() for actor in p.cast)
                or any(query in g.lower() for g in p.genres)
            ]

        if sort_by == "rating_desc":
            items.sort(key=lambda p: (p.rating, p.votes_count), reverse=True)
        elif sort_by == "popularity_desc":
            items.sort(key=lambda p: (p.votes_count, p.reviews_count, p.rating), reverse=True)
        elif sort_by == "year_desc":
            items.sort(key=lambda p: (p.year, p.rating), reverse=True)
        elif sort_by == "title_asc":
            items.sort(key=lambda p: p.title.lower())

        return [self._to_summary(p) for p in items]

    def get_production_details(self, production_id: str) -> Optional[Production]:
        return self._production_repo.get_by_id(production_id)

    def create_production(
        self, payload: ProductionCreate, created_by_user_id: Optional[str] = None
    ) -> Production:
        return self._production_repo.create_production(
            payload=payload, created_by_user_id=created_by_user_id
        )

    def add_review(
        self,
        production_id: str,
        payload: ReviewCreate,
        user_id: Optional[str] = None,
    ) -> tuple[Production, Review]:
        return self._production_repo.add_review(
            production_id=production_id,
            payload=payload,
            user_id=user_id,
        )

    def list_genres(self) -> list[dict[str, int | str]]:
        counts: dict[str, int] = {}
        for item in self._production_repo.get_all():
            for genre in item.genres:
                counts[genre] = counts.get(genre, 0) + 1
        sorted_genres = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
        return [{"name": name, "count": count} for name, count in sorted_genres]

    def get_platform_stats(self, user_id: Optional[str] = None) -> PlatformStats:
        items = self._production_repo.get_all()
        movies = [p for p in items if p.media_type == "movie"]
        series = [p for p in items if p.media_type == "series"]

        total_reviews = sum(len(p.reviews) for p in items)
        total_votes = sum(p.votes_count for p in items)
        avg_rating = (
            round(sum(p.rating for p in items) / len(items), 2) if items else 0.0
        )

        genres_breakdown: dict[str, int] = {}
        for item in items:
            for g in item.genres:
                genres_breakdown[g] = genres_breakdown.get(g, 0) + 1

        top_movies = sorted(movies, key=lambda p: (p.rating, p.votes_count), reverse=True)[:5]
        top_series = sorted(series, key=lambda p: (p.rating, p.votes_count), reverse=True)[:5]

        return PlatformStats(
            total_productions=len(items),
            movies_count=len(movies),
            series_count=len(series),
            total_reviews=total_reviews,
            total_votes=total_votes,
            average_platform_rating=avg_rating,
            watchlist_count=len(self._watchlist_repo.get_ids(user_id=user_id)),
            genres_breakdown=dict(
                sorted(genres_breakdown.items(), key=lambda kv: (-kv[1], kv[0]))
            ),
            top_movies=[self._to_summary(p) for p in top_movies],
            top_series=[self._to_summary(p) for p in top_series],
        )

    def get_watchlist(self, user_id: Optional[str] = None) -> WatchlistResponse:
        ids = self._watchlist_repo.get_ids(user_id=user_id)
        return WatchlistResponse(
            production_ids=ids,
            action="listed",
            count=len(ids),
            scope=user_id or "global_demo_profile",
        )

    def toggle_watchlist(
        self, production_id: str, user_id: Optional[str] = None
    ) -> WatchlistResponse:
        if self._production_repo.get_by_id(production_id) is None:
            raise KeyError(f"Nie znaleziono produkcji o ID '{production_id}'.")
        return self._watchlist_repo.toggle(production_id=production_id, user_id=user_id)


_SERVICE_SINGLETON_LOCK = threading.Lock()
_CATALOG_SERVICE_INSTANCE: Optional[CatalogService] = None


def get_catalog_service() -> CatalogService:
    """
    Wątkowo bezpieczna fabryka wstrzykiwania zależności (Dependency Injection) dla FastAPI.
    W Semestrze IV wystarczy w tym jednym miejscu przełączyć implementację na SqlProductionRepository.
    """
    global _CATALOG_SERVICE_INSTANCE
    if _CATALOG_SERVICE_INSTANCE is None:
        with _SERVICE_SINGLETON_LOCK:
            if _CATALOG_SERVICE_INSTANCE is None:
                production_repo = JsonProductionRepository(settings.productions_file)
                watchlist_repo = JsonWatchlistRepository(settings.watchlist_file)
                _CATALOG_SERVICE_INSTANCE = CatalogService(
                    production_repo=production_repo,
                    watchlist_repo=watchlist_repo,
                )
    return _CATALOG_SERVICE_INSTANCE
