"""
Modele recenzji i ocen społecznościowych (w stylu Filmweb: skala 1-10 + spojlery).
"""

from typing import Optional
from pydantic import BaseModel, Field, field_validator


class ReviewCreate(BaseModel):
    """Dane wejściowe dla żądania HTTP POST dodającego nową recenzję."""

    author: str = Field(
        ...,
        min_length=2,
        max_length=50,
        description="Nick lub imię autora recenzji",
        examples=["Kinoman_Adam"],
    )
    rating: int = Field(
        ...,
        ge=1,
        le=10,
        description="Ocena w skali Filmweb od 1 (Nieporozumienie) do 10 (Arcydzieło)",
        examples=[9],
    )
    headline: str = Field(
        ...,
        min_length=3,
        max_length=120,
        description="Krótki tytuł podsumowujący opinię",
        examples=["Wizualny majstersztyk i genialny dźwięk!"],
    )
    comment: str = Field(
        ...,
        min_length=10,
        max_length=1500,
        description="Pełna treść recenzji użytkownika",
        examples=["Jeden z najlepszych filmów sci-fi ostatniej dekady. Muzyka wbija w fotel."],
    )
    has_spoiler: bool = Field(
        default=False,
        description="Czy recenzja zdradza istotne elementy fabuły",
    )

    @field_validator("author", "headline", "comment", mode="before")
    @classmethod
    def strip_whitespace(cls, value: str) -> str:
        if not isinstance(value, str):
            return value
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Pole nie może składać się wyłącznie z białych znaków.")
        return cleaned


class Review(ReviewCreate):
    """Pełny model zapisanej recenzji zwracany przez API."""

    id: str
    production_id: str
    created_at: str
    likes_count: int = 0
    # Pola przygotowane pod relację z tabelą users i moderację admina w Semestrze IV:
    user_id: Optional[str] = None
    is_approved: bool = True
