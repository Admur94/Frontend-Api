"""
Fundament modułu bezpieczeństwa, ról użytkowników i autoryzacji (RBAC).
W Semestrze III wszystkie endpointy katalogu działają w trybie publicznym,
natomiast architektura zależności (FastAPI Depends) jest już gotowa pod:
- logowanie i rejestrację użytkowników (JWT Bearer),
- ochronę endpointów administracyjnych (Panel Administratora w Semestrze IV).
"""

from typing import Optional
from fastapi import Header, HTTPException, status
from app.models.user import CurrentUserContext, UserRole


def get_current_user_context(
    x_demo_role: Optional[str] = Header(
        default=None,
        description="[Podgląd pod Semestr IV] Opcjonalny nagłówek symulujący rolę (guest/user/admin).",
    )
) -> CurrentUserContext:
    """
    Zależność FastAPI zwracająca kontekst bieżącego użytkownika.
    W Semestrze IV nagłówek zostanie zastąpiony weryfikacją tokenu OAuth2PasswordBearer (JWT).
    """
    role = UserRole.GUEST
    if x_demo_role:
        normalized = x_demo_role.strip().lower()
        if normalized in {r.value for r in UserRole}:
            role = UserRole(normalized)

    return CurrentUserContext(
        user_id=None if role == UserRole.GUEST else f"sem4-preview-{role.value}",
        username="Gość (Semestr III)" if role == UserRole.GUEST else f"Demo {role.value.capitalize()}",
        role=role,
        is_authenticated=(role != UserRole.GUEST),
    )


def require_admin_role(user: CurrentUserContext) -> CurrentUserContext:
    """
    Strażnik uprawnień dla przyszłego Panelu Administratora (Semestr IV).
    """
    if user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Wymagane uprawnienia administratora (funkcja aktywowana w Semestrze IV).",
        )
    return user
