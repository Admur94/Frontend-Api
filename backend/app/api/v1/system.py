"""
Endpointy diagnostyczne, informacje o zespole projektowym oraz plan rozbudowy na Semestr IV.
"""

from datetime import datetime, timezone
from fastapi import APIRouter, Depends

from app.core.config import settings
from app.core.security import get_current_user_context
from app.models.user import CurrentUserContext, UserRole
from app.repositories.sql_repository import SEMESTER_4_SQL_SCHEMA_PREVIEW


router = APIRouter(tags=["System, Zespół i Architektura Semestr IV"])


@router.get(
    "/health",
    summary="[HTTP GET] Status serwera API oraz informacje o autorach projektu",
)
def health_check(
    user: CurrentUserContext = Depends(get_current_user_context),
) -> dict:
    """Zwraca potwierdzenie działania warstwy API wraz z danymi Zespołu 2."""
    return {
        "status": "online",
        "service": settings.app_name,
        "version": settings.app_version,
        "stage": settings.semester_stage,
        "storage_engine": f"{settings.storage_backend.upper()} Repository (trwały zapis plikowy)",
        "server_time_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "session_context": user.model_dump(),
        "team": {
            "group": settings.team_name,
            "members": [
                {
                    "name": "Adam Muras",
                    "album_id": "93289",
                    "responsibility": "Warstwa Frontend (UI/UX, HTML5/CSS3/ES6 Modules, integracja z REST API)",
                },
                {
                    "name": "Piotr Misiak",
                    "album_id": "127054",
                    "responsibility": "Warstwa Backend (Python FastAPI, modele Pydantic, wzorzec Repository, endpointy GET/POST)",
                },
            ],
        },
    }


@router.get(
    "/system/roadmap",
    summary="[HTTP GET] Plan rozbudowy architektury projektu na Semestr IV",
)
def get_semester_4_roadmap() -> dict:
    """Prezentuje gotowość obecnej architektury pod bazę SQL, użytkowników i Panel Admina."""
    return {
        "current_stage": "Semestr III — Działający system dwuwarstwowy (FastAPI + Frontend + JSON Repository)",
        "next_stage": "Semestr IV — Relacyjna baza danych SQL, Konta Użytkowników (JWT) oraz Panel Administratora",
        "prepared_foundations": [
            "Wzorzec Repository (IProductionRepository / IWatchlistRepository / IUserRepository) pozwalający podmienić JSON na SQLAlchemy bez zmian w kontrolerach i frontendzie.",
            "Modele ról użytkowników (RBAC): " + ", ".join(r.value for r in UserRole) + ".",
            "Pola relacyjne user_id, created_by_user_id, is_verified oraz is_approved uwzględnione już w obecnych modelach produkcji i recenzji.",
            "Klient HTTP na frontendzie przygotowany do automatycznego dołączania nagłówka Authorization: Bearer <JWT>.",
        ],
        "planned_semester_4_endpoints": [
            "POST /api/v1/auth/register — Rejestracja konta użytkownika (hashowanie Argon2)",
            "POST /api/v1/auth/login — Logowanie i wydanie tokenu JWT",
            "GET  /api/v1/users/me — Profil użytkownika, jego recenzje i indywidualna Moja Lista",
            "DELETE /api/v1/admin/reviews/{id} — Moderacja recenzji w Panelu Administratora",
            "PATCH  /api/v1/admin/productions/{id} — Edycja i weryfikacja katalogu przez Administratora",
        ],
        "sql_schema_preview": SEMESTER_4_SQL_SCHEMA_PREVIEW,
    }
