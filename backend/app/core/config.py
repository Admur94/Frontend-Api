"""
Centralna konfiguracja aplikacji CineWave REST API.
Autor API: Piotr Misiak (127054)
Przygotowano pod rozbudowę w IV semestrze (SQL Database + JWT Auth + Panel Admina).
"""

from dataclasses import dataclass, field
import os
from pathlib import Path


BASE_APP_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_APP_DIR / "data"


@dataclass(frozen=True)
class Settings:
    """Ustawienia środowiskowe i metadane projektu."""

    app_name: str = "CineWave REST API"
    app_version: str = "1.0.0"
    semester_stage: str = "Semestr III — System dwuwarstwowy (API + Frontend)"
    api_v1_prefix: str = "/api/v1"

    # Dane zespołu projektowego
    team_name: str = "Zespół 2 — Technologie internetowe (inż. zaoczne III, gr. 4)"
    backend_author: str = "Piotr Misiak (nr albumu: 127054)"
    frontend_author: str = "Adam Muras (nr albumu: 93289)"

    # Ścieżki warstwy persystencji JSON (Semestr III)
    data_dir: Path = DATA_DIR
    productions_file: Path = DATA_DIR / "productions.json"
    watchlist_file: Path = DATA_DIR / "watchlist.json"

    # Przełącznik warstwy danych: "json" (Semestr III) -> "sql" (Semestr IV)
    storage_backend: str = os.getenv("CINEWAVE_STORAGE", "json")

    # Konfiguracja przygotowana pod Semestr IV (SQLAlchemy + JWT Auth)
    database_url: str = os.getenv("CINEWAVE_DATABASE_URL", f"sqlite:///{DATA_DIR / 'cinewave.db'}")
    jwt_secret_key: str = os.getenv("CINEWAVE_JWT_SECRET", "cinewave-dev-secret-change-in-sem4")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # Konfiguracja CORS dla niezależnej warstwy Frontendu (np. Live Server / GitHub Pages)
    cors_origins: list[str] = field(default_factory=lambda: ["*"])


settings = Settings()
