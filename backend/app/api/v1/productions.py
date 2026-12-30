"""
Endpointy HTTP GET oraz HTTP POST dla katalogu filmów, seriali, statystyk i recenzji.
Autor warstwy API: Piotr Misiak (127054)
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel

from app.core.security import get_current_user_context
from app.models.production import (
    MediaType,
    PlatformStats,
    Production,
    ProductionCreate,
    ProductionSummary,
)
from app.models.review import Review, ReviewCreate
from app.models.user import CurrentUserContext
from app.services.catalog_service import CatalogService, SortOption, get_catalog_service


router = APIRouter(tags=["Katalog Filmów i Seriali (GET / POST)"])


class ReviewCreatedResponse(BaseModel):
    """Odpowiedź po pomyślnym dodaniu nowej recenzji przez HTTP POST."""

    message: str
    review: Review
    updated_rating: float
    updated_votes_count: int
    updated_reviews_count: int


@router.get(
    "/productions",
    response_model=list[ProductionSummary],
    summary="[HTTP GET] Pobierz listę filmów i seriali z filtrami",
)
def get_productions(
    media_type: Optional[MediaType] = Query(
        default=None, description="Filtr typu: 'movie' (filmy) lub 'series' (seriale)"
    ),
    genre: Optional[str] = Query(default=None, description="Filtr gatunku, np. 'Sci-Fi', 'Dramat'"),
    search: Optional[str] = Query(
        default=None, description="Wyszukiwanie po tytule, reżyserze, obsadzie lub gatunku"
    ),
    min_rating: Optional[float] = Query(
        default=None, ge=1.0, le=10.0, description="Minimalna średnia ocena (1-10)"
    ),
    featured_only: bool = Query(default=False, description="Tylko produkcje wyróżnione w Hero"),
    watchlist_only: bool = Query(default=False, description="Tylko produkcje z 'Mojej listy'"),
    sort_by: SortOption = Query(
        default="rating_desc",
        description="Sortowanie: rating_desc | popularity_desc | year_desc | title_asc",
    ),
    service: CatalogService = Depends(get_catalog_service),
    user: CurrentUserContext = Depends(get_current_user_context),
) -> list[ProductionSummary]:
    """Zwraca przefiltrowaną i posortowaną listę produkcji z katalogu."""
    return service.list_productions(
        media_type=media_type,
        genre=genre,
        search=search,
        min_rating=min_rating,
        featured_only=featured_only,
        watchlist_only=watchlist_only,
        sort_by=sort_by,
        user_id=user.user_id,
    )


@router.get(
    "/productions/{production_id}",
    response_model=Production,
    summary="[HTTP GET] Pobierz pełne szczegóły produkcji oraz recenzje",
)
def get_production_by_id(
    production_id: str,
    service: CatalogService = Depends(get_catalog_service),
) -> Production:
    """Zwraca szczegółową kartę filmu lub serialu wraz z listą recenzji społeczności."""
    production = service.get_production_details(production_id)
    if production is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Nie znaleziono produkcji o identyfikatorze '{production_id}'.",
        )
    return production


@router.post(
    "/productions",
    response_model=Production,
    status_code=status.HTTP_201_CREATED,
    summary="[HTTP POST] Dodaj nowy film lub serial do katalogu",
)
def create_production(
    payload: ProductionCreate,
    service: CatalogService = Depends(get_catalog_service),
    user: CurrentUserContext = Depends(get_current_user_context),
) -> Production:
    """Tworzy nowy rekord produkcji w repozytorium i zapisuje go trwale w bazie JSON."""
    return service.create_production(payload=payload, created_by_user_id=user.user_id)


@router.post(
    "/productions/{production_id}/reviews",
    response_model=ReviewCreatedResponse,
    status_code=status.HTTP_201_CREATED,
    summary="[HTTP POST] Dodaj recenzję i ocenę (1-10) dla wybranej produkcji",
)
def add_production_review(
    production_id: str,
    payload: ReviewCreate,
    service: CatalogService = Depends(get_catalog_service),
    user: CurrentUserContext = Depends(get_current_user_context),
) -> ReviewCreatedResponse:
    """Zapisuje nową recenzję użytkownika i automatycznie przelicza średnią ocen tytułu."""
    try:
        updated_production, created_review = service.add_review(
            production_id=production_id,
            payload=payload,
            user_id=user.user_id,
        )
    except KeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return ReviewCreatedResponse(
        message="Recenzja została zapisana, a średnia ocena zaktualizowana.",
        review=created_review,
        updated_rating=updated_production.rating,
        updated_votes_count=updated_production.votes_count,
        updated_reviews_count=updated_production.reviews_count,
    )


@router.get(
    "/genres",
    summary="[HTTP GET] Pobierz listę dostępnych gatunków wraz z liczbą tytułów",
)
def get_genres(
    service: CatalogService = Depends(get_catalog_service),
) -> list[dict[str, int | str]]:
    """Zwraca posortowaną listę gatunków filmowych i serialowych."""
    return service.list_genres()


@router.get(
    "/stats",
    response_model=PlatformStats,
    summary="[HTTP GET] Pobierz statystyki platformy oraz ranking TOP Filmweb/CineWave",
)
def get_stats(
    service: CatalogService = Depends(get_catalog_service),
    user: CurrentUserContext = Depends(get_current_user_context),
) -> PlatformStats:
    """Zwraca liczniki katalogu, średnią ocen oraz listy TOP 5 Filmów i TOP 5 Seriali."""
    return service.get_platform_stats(user_id=user.user_id)
