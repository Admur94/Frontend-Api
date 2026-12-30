"""
Modele dla funkcji 'Moja lista' (Watchlist — w stylu Netflix / Chcę obejrzeć z Filmwebu).
"""

from typing import Literal
from pydantic import BaseModel, Field


class WatchlistToggleRequest(BaseModel):
    """Dane wejściowe żądania HTTP POST dodającego lub usuwającego tytuł z 'Mojej listy'."""

    production_id: str = Field(..., min_length=1, description="Identyfikator filmu lub serialu")


class WatchlistResponse(BaseModel):
    """Stan listy 'Moja lista' zwracany przez API."""

    production_ids: list[str]
    action: Literal["added", "removed", "listed"]
    toggled_id: str = ""
    count: int
    # W Semestrze IV lista będzie powiązana z kontem zalogowanego użytkownika (user_id):
    scope: str = "global_demo_profile"
