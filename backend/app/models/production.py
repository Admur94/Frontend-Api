"""
Modele filmów, seriali oraz statystyk katalogu platformy CineWave.
"""

from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator
from app.models.review import Review


MediaType = Literal["movie", "series"]


class ProductionCreate(BaseModel):
    """Dane wejściowe dla żądania HTTP POST dodającego nowy film lub serial do katalogu."""

    title: str = Field(..., min_length=1, max_length=140, examples=["Blade Runner 2049"])
    original_title: str = Field(..., min_length=1, max_length=140, examples=["Blade Runner 2049"])
    media_type: MediaType = Field(..., description="Typ produkcji: 'movie' (film) lub 'series' (serial)")
    year: int = Field(..., ge=1895, le=2035, examples=[2017])
    director: str = Field(..., min_length=2, max_length=120, examples=["Denis Villeneuve"])
    duration: str = Field(..., min_length=2, max_length=60, examples=["2 godz. 44 min"])
    country: str = Field(default="USA", min_length=2, max_length=80, examples=["USA / Wielka Brytania"])
    age_rating: str = Field(default="16+", max_length=12, examples=["16+"])
    genres: list[str] = Field(..., min_length=1, examples=[["Sci-Fi", "Thriller"]])
    description: str = Field(..., min_length=15, max_length=2000)
    cast: list[str] = Field(default_factory=list, examples=[["Ryan Gosling", "Harrison Ford", "Ana de Armas"]])
    poster_url: str = Field(
        default="",
        max_length=500,
        description="Ścieżka do plakatu lokalnego lub pełny URL https://... (pusty = automatyczny plakat kinowy)",
    )
    backdrop_accent: str = Field(default="#e50914", max_length=20)
    initial_rating: float = Field(default=8.0, ge=1.0, le=10.0)
    featured: bool = Field(default=False)
    trailer_quote: str = Field(default="", max_length=220)

    @field_validator("title", "original_title", "director", "duration", "country", "description")
    @classmethod
    def clean_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Pole tekstowe nie może być puste.")
        return cleaned

    @field_validator("genres")
    @classmethod
    def clean_genres(cls, genres: list[str]) -> list[str]:
        cleaned = [g.strip() for g in genres if g and g.strip()]
        if not cleaned:
            raise ValueError("Należy wybrać co najmniej jeden gatunek.")
        return list(dict.fromkeys(cleaned))


class ProductionSummary(BaseModel):
    """Widok skrócony produkcji na listach katalogowych i w rankingu TOP."""

    id: str
    slug: str
    title: str
    original_title: str
    media_type: MediaType
    year: int
    director: str
    duration: str
    country: str
    age_rating: str
    genres: list[str]
    description: str
    cast: list[str]
    poster_url: str
    backdrop_accent: str
    rating: float
    votes_count: int
    reviews_count: int
    featured: bool
    trailer_quote: str
    created_at: str


class Production(ProductionSummary):
    """Pełny model produkcji wraz ze szczegółowymi recenzjami i metadanymi bazowymi."""

    base_rating: float
    base_votes: int
    reviews: list[Review] = Field(default_factory=list)
    # Pola przygotowane pod autoryzację i moderację w Semestrze IV:
    created_by_user_id: Optional[str] = None
    is_verified: bool = True


class PlatformStats(BaseModel):
    """Zagregowane statystyki platformy oraz rankingi TOP w stylu Filmweb."""

    total_productions: int
    movies_count: int
    series_count: int
    total_reviews: int
    total_votes: int
    average_platform_rating: float
    watchlist_count: int
    genres_breakdown: dict[str, int]
    top_movies: list[ProductionSummary]
    top_series: list[ProductionSummary]
