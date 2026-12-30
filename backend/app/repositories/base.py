"""
Abstrakcyjne interfejsy repozytoriów (Wzorzec Repository).
Dzięki zastosowaniu abstrakcji (ABC) logika biznesowa i endpointy FastAPI nie zależą
od sposobu zapisu danych. W Semestrze III używana jest implementacja JSON,
natomiast w Semestrze IV zostanie podmieniona 1:1 na implementację SQL (SQLAlchemy).
"""

from abc import ABC, abstractmethod
from typing import Optional
from app.models.production import Production, ProductionCreate
from app.models.review import Review, ReviewCreate
from app.models.user import UserCreate, UserPublic
from app.models.watchlist import WatchlistResponse


class IProductionRepository(ABC):
    """Kontrakt repozytorium filmów, seriali oraz recenzji."""

    @abstractmethod
    def get_all(self) -> list[Production]:
        """Zwraca wszystkie produkcje w katalogu."""

    @abstractmethod
    def get_by_id(self, production_id: str) -> Optional[Production]:
        """Wyszukuje pojedynczą produkcję po jej identyfikatorze lub slugu."""

    @abstractmethod
    def create_production(
        self, payload: ProductionCreate, created_by_user_id: Optional[str] = None
    ) -> Production:
        """Dodaje nową produkcję do katalogu i utrwala zmiany."""

    @abstractmethod
    def add_review(
        self,
        production_id: str,
        payload: ReviewCreate,
        user_id: Optional[str] = None,
    ) -> tuple[Production, Review]:
        """Dodaje recenzję do wskazanej produkcji, przelicza ocenę średnią i zapisuje stan."""


class IWatchlistRepository(ABC):
    """Kontrakt repozytorium listy 'Moja lista / Chcę obejrzeć'."""

    @abstractmethod
    def get_ids(self, user_id: Optional[str] = None) -> list[str]:
        """Pobiera identyfikatory zapisanych produkcji."""

    @abstractmethod
    def toggle(self, production_id: str, user_id: Optional[str] = None) -> WatchlistResponse:
        """Dodaje lub usuwa produkcję z listy obserwowanych."""


class IUserRepository(ABC):
    """
    [Fundament pod Semestr IV] Kontrakt repozytorium kont użytkowników i administratorów.
    """

    @abstractmethod
    def get_by_username(self, username: str) -> Optional[UserPublic]:
        """Pobiera użytkownika po nazwie konta."""

    @abstractmethod
    def create_user(self, payload: UserCreate) -> UserPublic:
        """Tworzy nowe konto z zahaszowanym hasłem."""
