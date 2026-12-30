"""
Modele filmów, seriali oraz statystyk katalogu platformy CineWave.
"""

import re
from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator, model_validator
from app.models.review import Review


MediaType = Literal["movie", "series"]

_MOVIE_HOURS_MINUTES_RE = re.compile(
    r"^(\d{1,2})\s*(?:godz\.?|godzin[ay]?|h)(?:\s*(\d{1,2})\s*(?:min\.?|minut[ay]?|m))?$",
    re.IGNORECASE,
)
_MOVIE_COLON_RE = re.compile(r"^(\d{1,2}):([0-5]\d)$")
_MOVIE_MINUTES_ONLY_RE = re.compile(r"^(\d{1,4})\s*(?:min\.?|minut[ay]?|m)$", re.IGNORECASE)
_SERIES_SEASONS_RE = re.compile(
    r"^(\d{1,3})\s*sezon(?:y|ów|ow)?(?:\s*[,(]?\s*(\d{1,4})\s*(?:odc\.?|odcink(?:i|ów|ow)?)\s*\)?)?$",
    re.IGNORECASE,
)
_SERIES_MINISERIES_RE = re.compile(
    r"^miniserial\s*\(\s*(\d{1,4})\s*(?:odc\.?|odcink(?:i|ów|ow)?)\s*\)$",
    re.IGNORECASE,
)
_SERIES_EPISODES_ONLY_RE = re.compile(
    r"^(\d{1,4})\s*(?:odc\.?|odcink(?:i|ów|ow)?)$",
    re.IGNORECASE,
)


def _is_valid_duration(value: str, media_type: MediaType) -> bool:
    if media_type == "series":
        seasons_match = _SERIES_SEASONS_RE.match(value)
        if seasons_match:
            seasons = int(seasons_match.group(1))
            episodes_raw = seasons_match.group(2)
            episodes = int(episodes_raw) if episodes_raw is not None else None
            return seasons >= 1 and (episodes is None or episodes >= 1)
        mini_match = _SERIES_MINISERIES_RE.match(value)
        if mini_match:
            return int(mini_match.group(1)) >= 1
        ep_match = _SERIES_EPISODES_ONLY_RE.match(value)
        return bool(ep_match and int(ep_match.group(1)) >= 1)

    hm_match = _MOVIE_HOURS_MINUTES_RE.match(value)
    if hm_match:
        hours = int(hm_match.group(1))
        minutes = int(hm_match.group(2)) if hm_match.group(2) is not None else 0
        return hours <= 24 and minutes <= 59 and (hours > 0 or minutes > 0)

    colon_match = _MOVIE_COLON_RE.match(value)
    if colon_match:
        hours = int(colon_match.group(1))
        minutes = int(colon_match.group(2))
        return hours <= 24 and (hours > 0 or minutes > 0)

    min_match = _MOVIE_MINUTES_ONLY_RE.match(value)
    if min_match:
        minutes = int(min_match.group(1))
        return 1 <= minutes <= 1440

    return False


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

    @field_validator(
        "title", "original_title", "director", "duration", "country", "description", mode="before"
    )
    @classmethod
    def clean_text(cls, value: str) -> str:
        if not isinstance(value, str):
            return value
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Pole tekstowe nie może być puste.")
        return cleaned

    @field_validator("poster_url", mode="before")
    @classmethod
    def clean_poster_url(cls, value: str) -> str:
        if value is None:
            return ""
        if not isinstance(value, str):
            return value
        cleaned = value.strip()
        if not cleaned:
            return ""
        lowered = cleaned.lower()
        if not (
            lowered.startswith("https://")
            or lowered.startswith("http://")
            or lowered.startswith("assets/")
        ):
            raise ValueError(
                "URL plakatu musi zaczynać się od http://, https:// lub assets/ (albo pozostać pusty)."
            )
        return cleaned

    @field_validator("genres")
    @classmethod
    def clean_genres(cls, genres: list[str]) -> list[str]:
        cleaned = [g.strip() for g in genres if g and g.strip()]
        if not cleaned:
            raise ValueError("Należy wybrać co najmniej jeden gatunek.")
        return list(dict.fromkeys(cleaned))

    @model_validator(mode="after")
    def validate_duration_format(self) -> "ProductionCreate":
        if not _is_valid_duration(self.duration, self.media_type):
            if self.media_type == "series":
                raise ValueError(
                    "Niepoprawny format czasu/sezonów dla serialu. "
                    "Wpisz np. „2 sezony (16 odc.)”, „1 sezon”, „10 odc.” lub „Miniserial (5 odc.)”."
                )
            raise ValueError(
                "Niepoprawny format czasu trwania dla filmu. "
                "Wpisz np. „2 godz. 18 min”, „125 min” lub „2:18”."
            )
        return self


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
