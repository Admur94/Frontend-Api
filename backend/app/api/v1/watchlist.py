"""
Endpointy HTTP GET oraz HTTP POST dla funkcji 'Moja lista' (Watchlist).
Autor warstwy API: Piotr Misiak (127054)
"""

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.security import get_current_user_context
from app.models.user import CurrentUserContext
from app.models.watchlist import WatchlistResponse, WatchlistToggleRequest
from app.services.catalog_service import CatalogService, get_catalog_service


router = APIRouter(prefix="/watchlist", tags=["Moja Lista / Watchlist (GET / POST)"])


@router.get(
    "",
    response_model=WatchlistResponse,
    summary="[HTTP GET] Pobierz identyfikatory produkcji zapisanych na 'Mojej liście'",
)
def get_watchlist(
    service: CatalogService = Depends(get_catalog_service),
    user: CurrentUserContext = Depends(get_current_user_context),
) -> WatchlistResponse:
    """Zwraca aktualną listę zapisanych tytułów."""
    return service.get_watchlist(user_id=user.user_id)


@router.post(
    "/toggle",
    response_model=WatchlistResponse,
    summary="[HTTP POST] Dodaj lub usuń produkcję z 'Mojej listy'",
)
def toggle_watchlist_item(
    payload: WatchlistToggleRequest,
    service: CatalogService = Depends(get_catalog_service),
    user: CurrentUserContext = Depends(get_current_user_context),
) -> WatchlistResponse:
    """Przełącza obecność wybranego filmu/serialu na liście do obejrzenia."""
    try:
        return service.toggle_watchlist(
            production_id=payload.production_id,
            user_id=user.user_id,
        )
    except KeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
