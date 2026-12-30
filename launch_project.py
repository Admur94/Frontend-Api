"""
Uniwersalny skrypt startowy projektu CineWave (Backend FastAPI + Frontend UI).
Działa na systemach Windows, macOS oraz Linux — odporny na spacje i polskie znaki w ścieżkach.

Zespół 2:
  - Adam Muras   (nr indeksu: 93289)  — Warstwa Frontend
  - Piotr Misiak (nr indeksu: 127054) — Warstwa Backend REST API
"""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser


ROOT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = ROOT_DIR / "backend"
FRONTEND_DIR = ROOT_DIR / "frontend"

API_URL = "http://127.0.0.1:8000"
API_HEALTH_URL = f"{API_URL}/api/v1/health"
API_DOCS_URL = f"{API_URL}/docs"
FRONTEND_URL = "http://127.0.0.1:5500"


def configure_console() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def is_url_up(url: str, timeout: float = 1.2) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            return 200 <= response.status < 400
    except (urllib.error.URLError, TimeoutError, OSError):
        return False


def get_venv_python() -> Path:
    if os.name == "nt":
        return BACKEND_DIR / ".venv" / "Scripts" / "python.exe"
    return BACKEND_DIR / ".venv" / "bin" / "python"


def ensure_backend_venv() -> Path:
    venv_python = get_venv_python()
    needs_install = not venv_python.exists()

    if not needs_install:
        check = subprocess.run(
            [str(venv_python), "-c", "import fastapi, uvicorn, pydantic"],
            capture_output=True,
        )
        needs_install = check.returncode != 0

    if needs_install:
        print("[1/3] Przygotowywanie środowiska Python (.venv) oraz instalacja zależności FastAPI...")
        subprocess.run([sys.executable, "-m", "venv", str(BACKEND_DIR / ".venv")], check=True)
        subprocess.run(
            [
                str(venv_python),
                "-m",
                "pip",
                "install",
                "--upgrade",
                "pip",
                "-r",
                str(BACKEND_DIR / "requirements.txt"),
            ],
            check=True,
        )
    else:
        print("[1/3] Wykryto gotowe środowisko Python (.venv) z zainstalowanym FastAPI.")

    return venv_python


def spawn_detached_server(command: list[str], cwd: Path, window_title: str) -> subprocess.Popen:
    if os.name == "nt":
        # Uruchamia osobne, czytelnie podpisane okno konsoli bez zagnieżdżonego cytowania cmd.exe
        return subprocess.Popen(
            command,
            cwd=str(cwd),
            creationflags=subprocess.CREATE_NEW_CONSOLE,
        )
    return subprocess.Popen(
        command,
        cwd=str(cwd),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )


def wait_until_ready(url: str, label: str, max_wait_seconds: float = 15.0) -> bool:
    deadline = time.monotonic() + max_wait_seconds
    while time.monotonic() < deadline:
        if is_url_up(url):
            return True
        time.sleep(0.25)
    print(f"[OSTRZEŻENIE] Przekroczono czas oczekiwania na start warstwy: {label} ({url})")
    return False


def main() -> int:
    configure_console()
    no_browser = "--no-browser" in sys.argv
    no_pause = "--no-pause" in sys.argv

    print("============================================================================")
    print("  CineWave — Dwuwarstwowa platforma filmowo-recenzencka (API + Frontend)")
    print("  Zespół 2: Adam Muras (93289) [Frontend] oraz Piotr Misiak (127054) [API]")
    print("============================================================================")
    print()

    try:
        venv_python = ensure_backend_venv()
    except subprocess.CalledProcessError as exc:
        print(f"\n[BŁĄD] Instalacja środowiska nie powiodła się (kod: {exc.returncode}).")
        return 1

    if is_url_up(API_HEALTH_URL):
        print(f"[2/3] Warstwa Backend REST API już działa pod adresem {API_URL}")
    else:
        print(f"[2/3] Uruchamianie warstwy Backend REST API ({API_URL})...")
        spawn_detached_server(
            [str(venv_python), "run_api.py"],
            cwd=BACKEND_DIR,
            window_title="CineWave Backend API (8000)",
        )

    if is_url_up(FRONTEND_URL):
        print(f"[3/3] Warstwa Frontend UI już działa pod adresem {FRONTEND_URL}")
    else:
        print(f"[3/3] Uruchamianie warstwy Frontend UI ({FRONTEND_URL})...")
        spawn_detached_server(
            [sys.executable, "-m", "http.server", "5500", "--bind", "127.0.0.1"],
            cwd=FRONTEND_DIR,
            window_title="CineWave Frontend UI (5500)",
        )

    print("\nWeryfikacja połączenia HTTP pomiędzy warstwami...")
    api_ok = wait_until_ready(API_HEALTH_URL, "Backend REST API")
    fe_ok = wait_until_ready(FRONTEND_URL, "Frontend HTTP Server")

    if api_ok and fe_ok:
        print("\n[SUKCES] Obie warstwy systemu działają prawidłowo!")
        print(f"  -> Aplikacja Frontend:       {FRONTEND_URL}")
        print(f"  -> Dokumentacja Swagger API: {API_DOCS_URL}")
        print(f"  -> Status JSON API:          {API_HEALTH_URL}")
        if not no_browser:
            print("\nOtwieranie aplikacji CineWave w domyślnej przeglądarce...")
            webbrowser.open(FRONTEND_URL)
    else:
        print("\n[UWAGA] Jedna z warstw nie odpowiedziała w oczekiwanym czasie. Sprawdź otwarte okna serwerów.")
        return 1

    if not no_pause and os.name == "nt":
        print("\nMożesz zamknąć to okno startowe (serwery działają w osobnych oknach).")
        print("Aby zatrzymać oba serwery jednym kliknięciem, uruchom plik stop_project.bat.")
        time.sleep(3)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
