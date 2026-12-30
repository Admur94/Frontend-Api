"""
Główny plik startowy aplikacji backendowej CineWave REST API (FastAPI).

Projekt: API plus Frontend — Technologie internetowe (inż. zaoczne III, gr. 4)
Zespół 2:
  - Piotr Misiak (nr albumu: 127054) — Warstwa Backend / REST API
  - Adam Muras   (nr albumu: 93289)  — Warstwa Frontend / UI & Integracja API
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_v1_router
from app.core.config import settings


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Dwuwarstwowy system katalogowania i oceniania filmów oraz seriali (w stylu **Netflix + Filmweb**).\n\n"
        "**Zespół 2 (Technologie internetowe — inż. zaoczne III, gr. 4):**\n"
        "- **Piotr Misiak (127054)** — Backend REST API, walidacja Pydantic, wzorzec Repository\n"
        "- **Adam Muras (93289)** — Frontend HTML5/CSS3/ES6+, UI/UX oraz integracja HTTP\n\n"
        "Architektura przygotowana pod rozbudowę w **IV semestrze** o relacyjną bazę SQL, "
        "uwierzytelnianie użytkowników JWT oraz Panel Administratora."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
)

# Konfiguracja CORS umożliwiająca komunikację z odseparowaną warstwą Frontendu
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_v1_router, prefix=settings.api_v1_prefix)


@app.get("/", tags=["Root"])
def root_welcome() -> dict:
    """Punkt powitalny API wskazujący dokumentację Swagger oraz endpointy v1."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "team": settings.team_name,
        "authors": {
            "backend_api": settings.backend_author,
            "frontend_ui": settings.frontend_author,
        },
        "endpoints": {
            "swagger_docs": "/docs",
            "redoc": "/redoc",
            "health": f"{settings.api_v1_prefix}/health",
            "productions_get_post": f"{settings.api_v1_prefix}/productions",
            "stats_get": f"{settings.api_v1_prefix}/stats",
            "watchlist_get_post": f"{settings.api_v1_prefix}/watchlist",
            "semester_4_roadmap": f"{settings.api_v1_prefix}/system/roadmap",
        },
    }
