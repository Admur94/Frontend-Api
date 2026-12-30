"""
Skrypt uruchamiający serwer CineWave REST API na porcie 8000.
Uruchomienie standardowe: python run_api.py
Tryb deweloperski z auto-reloadem: python run_api.py --reload
"""

import sys
import uvicorn


if __name__ == "__main__":
    enable_reload = "--reload" in sys.argv
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=enable_reload,
    )
