# 🎬 CineWave — Platforma Katalogowania i Recenzowania Filmów oraz Seriali (`API + Frontend`)

Projekt dwuwarstwowego systemu internetowego zrealizowany w ramach przedmiotu **Technologie internetowe** (*studia inżynierskie zaoczne, semestr III, grupa 4*).

**CineWave** łączy nowoczesny katalog streamingowy w estetyce **Netflix** ze społecznościowym systemem ocen (skala 1–10), recenzji ze znacznikami spojlerów oraz rankingiem **TOP** inspirowanym serwisem **Filmweb**.

---

## 👥 Zespół projektowy — Zespół 2

| Imię i nazwisko | Nr indeksu | Rola i zakres odpowiedzialności w projekcie |
| :--- | :---: | :--- |
| **Adam Muras** | `93289` | **Warstwa Frontend (`frontend/`)** — architektura UI/UX, responsywne komponenty HTML5/CSS3, modułowy JavaScript ES6+, dynamiczne plakaty SVG, integracja HTTP (`fetch` GET/POST) |
| **Piotr Misiak** | `127054` | **Warstwa Backend (`backend/`)** — REST API w Python FastAPI, walidacja modeli Pydantic v2, wzorzec projektowy Repository z trwałą persystencją JSON, endpointy `HTTP GET` i `HTTP POST`, testy automatyczne `pytest` |

---

## 🏗️ Architektura systemu dwuwarstwowego

Aplikacja została zaprojektowana z pełną separacją warstw (**Frontend** oraz **REST API** komunikujące się przez protokół HTTP/JSON z obsługą CORS) oraz przygotowana konstrukcyjnie pod dalszą rozbudowę w **IV semestrze** (relacyjna baza danych SQL, konta użytkowników JWT oraz Panel Administratora).

```mermaid
flowchart LR
    subgraph FE["Warstwa Frontend — Adam Muras (93289)"]
        UI["Interfejs HTML5 / CSS3\n(Hero, Katalog, Ranking TOP, Modale)"]
        STORE["Centralny Store ES6\n(Filtry, Watchlist, Sesja)"]
        CLIENT["Klient HTTP (apiClient.js)\nfetch GET / POST + telemetria"]
        UI --> STORE --> CLIENT
    end

    subgraph API["Warstwa Backend REST API — Piotr Misiak (127054)"]
        ROUTER["Kontrolery FastAPI (/api/v1)\nWalidacja Pydantic v2"]
        SERVICE["Warstwa Logiki (CatalogService)\nFiltry, Rankingi, Przeliczanie ocen"]
        REPO["Interfejs IProductionRepository\n(Wzorzec Repository / ABC)"]
        JSON_DB[("JsonRepository\nproductions.json / watchlist.json\n(Semestr III — aktywne)")]
        SQL_DB[("SqlProductionRepository\nSQLAlchemy + Users + Admin\n(Semestr IV — przygotowane)")]

        ROUTER --> SERVICE --> REPO
        REPO --> JSON_DB
        REPO -. "Podmiana 1:1 w Sem. IV" .-> SQL_DB
    end

    CLIENT <== "HTTP GET / HTTP POST (JSON)" ==> ROUTER
```

---

## 🔌 Dokumentacja Endpointów REST API (`HTTP GET` oraz `HTTP POST`)

Po uruchomieniu backendu pełna interaktywna dokumentacja **OpenAPI / Swagger UI** jest dostępna pod adresem:
👉 **`http://127.0.0.1:8000/docs`** (oraz ReDoc: `http://127.0.0.1:8000/redoc`).

| Metoda HTTP | Ścieżka endpointu | Opis działania |
| :---: | :--- | :--- |
| **`GET`** | `/api/v1/health` | Status serwera API, aktywny silnik danych oraz metadane Zespołu 2 |
| **`GET`** | `/api/v1/productions` | Pobieranie katalogu filmów i seriali z filtrami (`media_type`, `genre`, `search`, `featured_only`, `watchlist_only`, `sort_by`) |
| **`GET`** | `/api/v1/productions/{id}` | Szczegółowa karta wybranego filmu lub serialu wraz z listą recenzji użytkowników |
| **`GET`** | `/api/v1/genres` | Lista wszystkich gatunków w katalogu wraz z liczbą przypisanych tytułów |
| **`GET`** | `/api/v1/stats` | Zagregowane statystyki platformy oraz ranking **TOP 5 Filmów** i **TOP 5 Seriali** |
| **`GET`** | `/api/v1/watchlist` | Pobranie identyfikatorów produkcji zapisanych na liście *„Moja lista”* |
| **`GET`** | `/api/v1/system/roadmap` | Specyfikacja architektury i docelowego schematu SQL przygotowanego na IV semestr |
| **`POST`** | `/api/v1/productions` | **Dodanie nowego filmu lub serialu** do katalogu (walidacja Pydantic + trwały zapis JSON, status `201 Created`) |
| **`POST`** | `/api/v1/productions/{id}/reviews` | **Dodanie nowej recenzji i oceny (1–10)** wraz z automatycznym przeliczeniem średniej ważonej tytułu (`201 Created`) |
| **`POST`** | `/api/v1/watchlist/toggle` | **Dodanie lub usunięcie** wybranej produkcji z listy *„Moja lista”* |

---

## 🚀 Szybkie uruchomienie projektu

### Wymagania
- **Python 3.11+** (z modułem `venv` oraz `pip`)
- Dowolna nowoczesna przeglądarka internetowa

### Opcja A: Jednym kliknięciem na systemie Windows (Zalecane)
Kliknij dwukrotnie plik **`start_project.bat`** w głównym katalogu repozytorium (lub uruchom uniwersalny skrypt `python launch_project.py` na Windows / macOS / Linux). Skrypt automatycznie:
1. Utworzy środowisko wirtualne `.venv` i zainstaluje wymagane biblioteki (jeśli jeszcze nie istnieją),
2. Uruchomi serwer **FastAPI** na `http://127.0.0.1:8000` (lub wykorzysta już działający),
3. Uruchomi serwer **Frontendu** na `http://127.0.0.1:5500`, zaczeka na gotowość obu warstw i otworzy aplikację w przeglądarce.

> **Zatrzymanie serwerów:** Aby zamknąć oba serwery jednym kliknięciem, uruchom plik **`stop_project.bat`** (lub zamknij ich okna konsoli).

### Opcja B: Uruchomienie ręczne w dwóch terminalach

**Terminal 1 — Warstwa Backend API (`port 8000`):**
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python run_api.py
```

**Terminal 2 — Warstwa Frontend (`port 5500`):**
```powershell
cd frontend
python -m http.server 5500 --bind 127.0.0.1
```
Następnie otwórz w przeglądarce adres: **`http://127.0.0.1:5500`**.

### Opcja C: Publikacja w internecie za darmo (Zero instalacji Pythona dla odwiedzających!)
Projekt zawiera gotowy plik Blueprint [`render.yaml`](./render.yaml) dla **Render.com** oraz workflow GitHub Actions [`.github/workflows/deploy-frontend.yml`](./.github/workflows/deploy-frontend.yml) dla **GitHub Pages**.  
👉 Pełna instrukcja wystawienia strony pod publiczny link `https://...` w 5 minut znajduje się w pliku **[DEPLOYMENT.md](./DEPLOYMENT.md)**.

### Uruchomienie testów automatycznych API (`pytest`)
```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

---

## 📂 Struktura repozytorium

```text
CineWave/
├── backend/                        # Warstwa REST API — Piotr Misiak (127054)
│   ├── app/
│   │   ├── api/v1/                 # Kontrolery HTTP GET i HTTP POST (productions, watchlist, system)
│   │   ├── core/                   # Konfiguracja i moduł ról bezpieczeństwa RBAC pod Semestr IV
│   │   ├── data/                   # Bogaty seed startowy (14 produkcji) oraz pliki JSON repozytorium
│   │   ├── models/                 # Schematy domenowe i DTO (Production, Review, Watchlist, User)
│   │   ├── repositories/           # Interfejsy ABC, aktywne JsonRepository oraz szkielet SqlRepository
│   │   ├── services/               # Logika biznesowa, filtrowanie i przeliczanie ocen społeczności
│   │   └── main.py                 # Punkt wejścia FastAPI + konfiguracja CORS i OpenAPI
│   ├── tests/
│   │   └── test_api.py             # Testy integracyjne endpointów GET i POST (pytest)
│   ├── requirements.txt
│   └── run_api.py
├── frontend/                       # Warstwa Frontend — Adam Muras (93289)
│   ├── assets/posters/             # Kolekcja 14 autorskich plakatów wektorowych SVG
│   ├── css/                        # Zmienne projektowe, układ strony (Grid/Flex) oraz komponenty UI
│   ├── js/
│   │   ├── services/apiClient.js   # Klient HTTP (fetch GET/POST, telemetria, wsparcie Bearer JWT)
│   │   ├── state/store.js          # Centralny stan aplikacji
│   │   ├── ui/                     # Moduły renderujące Hero, Katalog, Ranking TOP, Modale i Formularze
│   │   ├── utils/helpers.js        # Ochrona XSS i dynamiczny generator plakatów SVG dla nowych tytułów
│   │   ├── app.js                  # Główny kontroler zdarzeń
│   │   └── config.js               # Konfiguracja endpointu API i skali ocen Filmweb (1-10)
│   └── index.html
├── .gitignore
├── README.md
├── launch_project.py               # Wieloplatformowy koordynator startu API + Frontendu
├── start_project.bat               # Uruchamianie projektu jednym kliknięciem (Windows)
└── stop_project.bat                # Zatrzymywanie obu serwerów jednym kliknięciem (Windows)
```

---

## 🔮 Przygotowanie pod rozbudowę w IV semestrze (Baza SQL, Użytkownicy, Administrator)

Projekt został od początku zaprojektowany tak, aby w **IV semestrze** rozbudowa o relacyjną bazę danych oraz system kont nie wymagała przepisywania istniejącego kodu:

1. **Warstwa Bazy Danych (`SQLAlchemy 2.0` / PostgreSQL / SQLite)**:
   - Operacje odczytu i zapisu przechodzą przez abstrakcyjne kontrakty `IProductionRepository` oraz `IWatchlistRepository` (`backend/app/repositories/base.py`).
   - W pliku `backend/app/repositories/sql_repository.py` przygotowano już pełny schemat relacyjny 4 tabel (`users`, `productions`, `reviews`, `user_watchlist`) oraz klasę `SqlProductionRepository`.
2. **Konta Użytkowników i Autoryzacja (`JWT Bearer`)**:
   - Modele `UserRole` (`guest`, `user`, `moderator`, `admin`), `UserCreate`, `UserPublic` oraz zależność `get_current_user_context` (`backend/app/core/security.py`) są już wpięte w endpointy FastAPI.
   - Klient `frontend/js/services/apiClient.js` posiada wbudowaną obsługę nagłówka `Authorization: Bearer <token>` oraz podgląd ról w *Monitorze API*.
3. **Panel Administratora i Moderacja**:
   - Rekordy produkcji oraz recenzji posiadają już atrybuty relacyjne `created_by_user_id`, `user_id`, `is_verified` oraz `is_approved`, co umożliwi natychmiastowe wdrożenie zatwierdzania oraz moderacji treści przez rolę `admin`.
