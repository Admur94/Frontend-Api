"""
[Fundament pod Semestr IV] Szkielet repozytorium relacyjnej bazy danych SQL (SQLAlchemy 2.0).

Ten moduł dokumentuje docelowy schemat tabel (users, productions, reviews, user_watchlist)
oraz klasę SqlProductionRepository implementującą dokładnie ten sam interfejs IProductionRepository,
którego używa warstwa serwisów i endpointów FastAPI w Semestrze III.

Aby aktywować bazę SQL w Semestrze IV:
1. Odkomentuj `sqlalchemy`, `alembic`, `pyjwt` oraz `pwdlib[argon2]` w `requirements.txt`.
2. Ustaw zmienną środowiskową `CINEWAVE_STORAGE=sql` oraz `CINEWAVE_DATABASE_URL`.
3. Podmień fabrykę repozytorium w `app/services/catalog_service.py` na `SqlProductionRepository`.
"""

from typing import Optional
from app.models.production import Production, ProductionCreate
from app.models.review import Review, ReviewCreate
from app.repositories.base import IProductionRepository


SEMESTER_4_SQL_SCHEMA_PREVIEW = """
-- Docelowy schemat relacyjny dla Semestru IV (PostgreSQL / SQLite):
CREATE TABLE users (
    id VARCHAR(36) PRIMARY KEY,
    username VARCHAR(40) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'user', -- 'user' | 'moderator' | 'admin'
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL
);

CREATE TABLE productions (
    id VARCHAR(120) PRIMARY KEY,
    slug VARCHAR(120) UNIQUE NOT NULL,
    title VARCHAR(140) NOT NULL,
    original_title VARCHAR(140) NOT NULL,
    media_type VARCHAR(16) NOT NULL,
    year INTEGER NOT NULL,
    director VARCHAR(120) NOT NULL,
    duration VARCHAR(60) NOT NULL,
    country VARCHAR(80) NOT NULL,
    age_rating VARCHAR(12) NOT NULL,
    description TEXT NOT NULL,
    poster_url VARCHAR(500) NOT NULL,
    backdrop_accent VARCHAR(20) NOT NULL,
    base_rating NUMERIC(4,2) NOT NULL,
    base_votes INTEGER NOT NULL,
    featured BOOLEAN NOT NULL DEFAULT FALSE,
    is_verified BOOLEAN NOT NULL DEFAULT TRUE,
    created_by_user_id VARCHAR(36) REFERENCES users(id),
    created_at TIMESTAMP NOT NULL
);

CREATE TABLE reviews (
    id VARCHAR(36) PRIMARY KEY,
    production_id VARCHAR(120) NOT NULL REFERENCES productions(id) ON DELETE CASCADE,
    user_id VARCHAR(36) REFERENCES users(id) ON DELETE SET NULL,
    author VARCHAR(50) NOT NULL,
    rating SMALLINT NOT NULL CHECK (rating BETWEEN 1 AND 10),
    headline VARCHAR(120) NOT NULL,
    comment TEXT NOT NULL,
    has_spoiler BOOLEAN NOT NULL DEFAULT FALSE,
    is_approved BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL
);

CREATE TABLE user_watchlist (
    user_id VARCHAR(36) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    production_id VARCHAR(120) NOT NULL REFERENCES productions(id) ON DELETE CASCADE,
    added_at TIMESTAMP NOT NULL,
    PRIMARY KEY (user_id, production_id)
);
""".strip()


class SqlProductionRepository(IProductionRepository):
    """Szablon repozytorium SQLAlchemy przygotowany do rozwinięcia w Semestrze IV."""

    def get_all(self) -> list[Production]:
        raise NotImplementedError("Warstwa SQL zostanie aktywowana w Semestrze IV (obecnie aktywna: JSON).")

    def get_by_id(self, production_id: str) -> Optional[Production]:
        raise NotImplementedError("Warstwa SQL zostanie aktywowana w Semestrze IV (obecnie aktywna: JSON).")

    def create_production(
        self, payload: ProductionCreate, created_by_user_id: Optional[str] = None
    ) -> Production:
        raise NotImplementedError("Warstwa SQL zostanie aktywowana w Semestrze IV (obecnie aktywna: JSON).")

    def add_review(
        self,
        production_id: str,
        payload: ReviewCreate,
        user_id: Optional[str] = None,
    ) -> tuple[Production, Review]:
        raise NotImplementedError("Warstwa SQL zostanie aktywowana w Semestrze IV (obecnie aktywna: JSON).")
