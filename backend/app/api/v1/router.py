"""Główny router spinający moduły API w wersji v1."""

from fastapi import APIRouter

from app.api.v1.productions import router as productions_router
from app.api.v1.system import router as system_router
from app.api.v1.watchlist import router as watchlist_router


api_v1_router = APIRouter()
api_v1_router.include_router(system_router)
api_v1_router.include_router(productions_router)
api_v1_router.include_router(watchlist_router)
