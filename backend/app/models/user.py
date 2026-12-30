"""
Modele użytkowników i ról przygotowane pod rozbudowę projektu w IV semestrze
(konta użytkowników, logowanie JWT, profil ocen oraz Panel Administratora).
"""

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class UserRole(str, Enum):
    """Role w systemie kontroli dostępu (RBAC)."""

    GUEST = "guest"
    USER = "user"
    MODERATOR = "moderator"
    ADMIN = "admin"


class CurrentUserContext(BaseModel):
    """Kontekst sesji przekazywany do endpointów API."""

    user_id: Optional[str] = None
    username: str = "Gość"
    role: UserRole = UserRole.GUEST
    is_authenticated: bool = False


class UserCreate(BaseModel):
    """Schemat rejestracji konta (Semestr IV)."""

    username: str = Field(..., min_length=3, max_length=40)
    email: str = Field(..., min_length=5, max_length=120)
    password: str = Field(..., min_length=8, max_length=128)


class UserPublic(BaseModel):
    """Publiczna reprezentacja konta użytkownika (Semestr IV)."""

    id: str
    username: str
    email: str
    role: UserRole = UserRole.USER
    is_active: bool = True
    created_at: str
