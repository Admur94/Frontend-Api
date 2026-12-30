"""
Implementacja repozytorium z trwałym zapisem do plików JSON (Semestr III).
Zapewnia:
- automatyczne inicjowanie bogatej bazy startowej przy pierwszym uruchomieniu,
- atomowy zapis UTF-8 (rekordy dodane przez HTTP POST pozostają po restarcie serwera),
- dynamiczne przeliczanie średniej ocen i liczby głosów w stylu Filmwebu.
"""

from datetime import datetime, timezone
import json
from pathlib import Path
import re
import threading
from typing import Any, Optional
import unicodedata
import uuid

from app.data.seed_data import INITIAL_WATCHLIST_IDS, get_initial_productions
from app.models.production import Production, ProductionCreate
from app.models.review import Review, ReviewCreate
from app.models.watchlist import WatchlistResponse
from app.repositories.base import IProductionRepository, IWatchlistRepository


def _slugify(text: str) -> str:
    """Tworzy czytelny identyfikator URL na podstawie polskiego tytułu."""
    polish_map = str.maketrans("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ", "acelnoszzACELNOSZZ")
    normalized = unicodedata.normalize("NFKD", text.translate(polish_map))
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii").lower()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text).strip("-")
    return slug or f"produkcja-{uuid.uuid4().hex[:8]}"


def _compute_rating_stats(base_rating: float, base_votes: int, reviews: list[dict[str, Any]]) -> tuple[float, int]:
    """Wylicza ważoną średnią ocen społeczności oraz łączną liczbę głosów."""
    approved_reviews = [r for r in reviews if r.get("is_approved", True)]
    total_votes = base_votes + len(approved_reviews)
    if total_votes <= 0:
        return round(base_rating, 2), 0
    weighted_sum = (base_rating * base_votes) + sum(int(r["rating"]) for r in approved_reviews)
    return round(weighted_sum / total_votes, 2), total_votes


_FILE_IO_LOCK = threading.RLock()


class JsonProductionRepository(IProductionRepository):
    """Repozytorium JSON obsługujące filmy, seriale oraz recenzje."""

    def __init__(self, file_path: Path) -> None:
        self._file_path = file_path
        self._lock = _FILE_IO_LOCK
        self._ensure_initialized()

    def _ensure_initialized(self) -> None:
        with self._lock:
            self._file_path.parent.mkdir(parents=True, exist_ok=True)
            if not self._file_path.exists():
                seed = [self._hydrate_record(item) for item in get_initial_productions()]
                self._atomic_write(seed)

    def _hydrate_record(self, raw: dict[str, Any]) -> dict[str, Any]:
        reviews = raw.get("reviews", [])
        base_rating = float(raw.get("base_rating", raw.get("rating", 8.0)))
        base_votes = int(raw.get("base_votes", 10))
        avg_rating, votes_count = _compute_rating_stats(base_rating, base_votes, reviews)

        hydrated = dict(raw)
        hydrated["base_rating"] = base_rating
        hydrated["base_votes"] = base_votes
        hydrated["rating"] = avg_rating
        hydrated["votes_count"] = votes_count
        hydrated["reviews_count"] = len(reviews)
        hydrated["reviews"] = reviews
        return hydrated

    def _read_raw(self) -> list[dict[str, Any]]:
        with self._lock:
            self._ensure_initialized()
            content = self._file_path.read_text(encoding="utf-8")
            data = json.loads(content)
            return [self._hydrate_record(item) for item in data]

    def _atomic_write(self, records: list[dict[str, Any]]) -> None:
        temp_path = self._file_path.with_name(f"{self._file_path.name}.{uuid.uuid4().hex}.tmp")
        temp_path.write_text(
            json.dumps(records, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        temp_path.replace(self._file_path)

    def get_all(self) -> list[Production]:
        records = self._read_raw()
        return [Production.model_validate(item) for item in records]

    def get_by_id(self, production_id: str) -> Optional[Production]:
        normalized = production_id.strip().lower()
        for item in self._read_raw():
            if item["id"].lower() == normalized or item["slug"].lower() == normalized:
                return Production.model_validate(item)
        return None

    def create_production(
        self, payload: ProductionCreate, created_by_user_id: Optional[str] = None
    ) -> Production:
        with self._lock:
            records = self._read_raw()
            existing_ids = {item["id"] for item in records}
            base_slug = _slugify(payload.title)
            unique_id = base_slug
            suffix = 2
            while unique_id in existing_ids:
                unique_id = f"{base_slug}-{suffix}"
                suffix += 1

            now_iso = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
            new_record = self._hydrate_record(
                {
                    "id": unique_id,
                    "slug": unique_id,
                    "title": payload.title,
                    "original_title": payload.original_title,
                    "media_type": payload.media_type,
                    "year": payload.year,
                    "director": payload.director,
                    "duration": payload.duration,
                    "country": payload.country,
                    "age_rating": payload.age_rating,
                    "genres": payload.genres,
                    "description": payload.description,
                    "cast": [c.strip() for c in payload.cast if c and c.strip()],
                    "poster_url": payload.poster_url.strip(),
                    "backdrop_accent": payload.backdrop_accent,
                    "base_rating": round(payload.initial_rating, 2),
                    "base_votes": 1,
                    "featured": payload.featured,
                    "trailer_quote": payload.trailer_quote.strip()
                    or f"Nowość w katalogu CineWave ({payload.year}) w reżyserii: {payload.director}.",
                    "created_at": now_iso,
                    "created_by_user_id": created_by_user_id,
                    "is_verified": True,
                    "reviews": [],
                }
            )
            records.insert(0, new_record)
            self._atomic_write(records)
            return Production.model_validate(new_record)

    def add_review(
        self,
        production_id: str,
        payload: ReviewCreate,
        user_id: Optional[str] = None,
    ) -> tuple[Production, Review]:
        with self._lock:
            records = self._read_raw()
            normalized = production_id.strip().lower()
            target_index = next(
                (
                    idx
                    for idx, item in enumerate(records)
                    if item["id"].lower() == normalized or item["slug"].lower() == normalized
                ),
                None,
            )
            if target_index is None:
                raise KeyError(f"Nie znaleziono produkcji o ID '{production_id}'.")

            now_iso = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
            review_dict = {
                "id": f"rev-{uuid.uuid4().hex[:10]}",
                "production_id": records[target_index]["id"],
                "author": payload.author,
                "rating": payload.rating,
                "headline": payload.headline,
                "comment": payload.comment,
                "has_spoiler": payload.has_spoiler,
                "created_at": now_iso,
                "likes_count": 0,
                "user_id": user_id,
                "is_approved": True,
            }
            records[target_index].setdefault("reviews", []).insert(0, review_dict)
            updated_record = self._hydrate_record(records[target_index])
            records[target_index] = updated_record
            self._atomic_write(records)

            return (
                Production.model_validate(updated_record),
                Review.model_validate(review_dict),
            )


class JsonWatchlistRepository(IWatchlistRepository):
    """Repozytorium JSON obsługujące listę 'Moja lista'."""

    def __init__(self, file_path: Path) -> None:
        self._file_path = file_path
        self._lock = _FILE_IO_LOCK
        self._ensure_initialized()

    def _ensure_initialized(self) -> None:
        with self._lock:
            self._file_path.parent.mkdir(parents=True, exist_ok=True)
            if not self._file_path.exists():
                self._write_ids(list(INITIAL_WATCHLIST_IDS))

    def _read_ids(self) -> list[str]:
        with self._lock:
            self._ensure_initialized()
            raw = json.loads(self._file_path.read_text(encoding="utf-8"))
            return list(dict.fromkeys(raw.get("production_ids", [])))

    def _write_ids(self, ids: list[str]) -> None:
        temp_path = self._file_path.with_name(f"{self._file_path.name}.{uuid.uuid4().hex}.tmp")
        temp_path.write_text(
            json.dumps({"production_ids": ids}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        temp_path.replace(self._file_path)

    def get_ids(self, user_id: Optional[str] = None) -> list[str]:
        return self._read_ids()

    def toggle(self, production_id: str, user_id: Optional[str] = None) -> WatchlistResponse:
        with self._lock:
            ids = self._read_ids()
            if production_id in ids:
                ids.remove(production_id)
                action = "removed"
            else:
                ids.insert(0, production_id)
                action = "added"
            self._write_ids(ids)
            return WatchlistResponse(
                production_ids=ids,
                action=action,
                toggled_id=production_id,
                count=len(ids),
                scope=user_id or "global_demo_profile",
            )
