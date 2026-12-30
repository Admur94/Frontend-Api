# ☁️ Darmowa publikacja w internecie krok po kroku (GitHub Pages + Render.com)

Dzięki tej instrukcji wystawicie **CineWave** pod publiczny adres `https://...` całkowicie **za darmo (0 zł, bez podawania karty płatniczej)**.  
Po wdrożeniu każdy (wykładowca, kolega z grupy, rekruter) otworzy stronę jednym kliknięciem w przeglądarce lub na telefonie — **bez instalowania Pythona**.

---

## Krok 1: Wrzucenie projektu na publiczne repozytorium GitHub *(ok. 2 minuty)*

> Widzę, że na Twoim komputerze nie ma jeszcze zainstalowanego programu `git` w konsoli — najwygodniej wrzucicie więc projekt przez darmową aplikację **GitHub Desktop** (zero wpisywania komend!).

1. Pobierz i zaloguj się do **[GitHub Desktop](https://desktop.github.com/)**.
2. Kliknij **File → Add local repository** (lub *Create a New Repository*) i wskaż folder **`D:\Nowy folder\CineWave`** (jeśli zapyta o utworzenie repozytorium w tym folderze — kliknij *create a repository*, nazwa: `CineWave`).
3. Wpisz tytuł pierwszego commita (np. `Inicjalizacja projektu CineWave - Zespol 2`) i kliknij **Commit to main**.
4. Kliknij u góry **Publish repository**:
   - **WAŻNE:** Odznacz pole *„Keep this code private”* — w poleceniu wykładowcy wymagane jest **publiczne repozytorium**!
   - Kliknij **Publish Repository**.
5. *(Opcjonalnie pod ładną historię pracy w grupie)*: Na stronie GitHub wejdź w **Settings → Collaborators → Add people** i zaproś kolegę (**Piotra Misiaka**), żeby też mógł wprowadzić choć 1 drobny commit (np. edycję `README.md`) ze swojego konta.

---

## Krok 2: Darmowe uruchomienie Backend API na Render.com *(ok. 2 minuty)*

W głównym folderze projektu przygotowałem już gotowy plik **[`render.yaml`](./render.yaml)**, dzięki któremu Render sam skonfiguruje całe FastAPI!

1. Wejdź na **[https://render.com](https://render.com)** i kliknij **Get Started for Free** → zaloguj się jednym kliknięciem przez **Continue with GitHub**.
2. W panelu Render kliknij przycisk **New +** (prawy górny róg) → wybierz **Blueprint** *(albo Web Service)*.
   - **Sposób przez Blueprint (automatyczny):** Wybierz swoje repozytorium `CineWave` i kliknij **Apply**. Render sam odczyta plik `render.yaml`, wybierze plan **Free** i zbuduje API!
   - **Sposób ręczny przez Web Service (alternatywnie):** Wybierz repozytorium `CineWave`, ustaw:
     - **Root Directory:** `backend`
     - **Runtime:** `Python 3`
     - **Build Command:** `pip install -r requirements.txt`
     - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
     - **Instance Type:** **Free ($0 / month)** → kliknij **Deploy Web Service**.
3. Po ok. 1–2 minutach na górze strony w Renderze pojawi się zielony napis **Live** oraz publiczny link Twojego API, np.:
   ```text
   https://cinewave-api-xxxx.onrender.com
   ```
   *(Gdy klikniesz ten link z dopiskiem `/docs`, zobaczysz w chmurze Wasz Swagger UI!)*

---

## Krok 3: Podpięcie linku API i włączenie darmowego GitHub Pages dla Frontendu *(1 minuta)*

1. Skopiuj wygenerowany przez Render adres swojego API (np. `https://cinewave-api-xxxx.onrender.com`).
2. Otwórz plik **`frontend/js/config.js`** (nawet bezpośrednio w przeglądarce na GitHubie klikając ikonę ołówka ✏️ *Edit this file*) i wklej swój link w linii **13**:
   ```javascript
   export const CLOUD_API_ORIGIN = "https://TWOJ-DOKLADNY-LINK.onrender.com";
   ```
   Zapisz zmianę (**Commit changes**).
3. Na stronie swojego repozytorium na GitHubie wejdź w zakładkę **Settings** → w menu po lewej kliknij **Pages**.
4. W sekcji **Build and deployment → Source** zmień z *Deploy from a branch* na **`GitHub Actions`**.
   - Nic więcej nie musisz klikać! Przygotowany w repozytorium plik [`.github/workflows/deploy-frontend.yml`](./.github/workflows/deploy-frontend.yml) automatycznie opublikuje folder `frontend/`.
5. Po ok. 30 sekundach w zakładce **Actions** (oraz **Settings → Pages**) pojawi się gotowy, publiczny link do Waszej strony:
   ```text
   https://TWOJ-LOGIN.github.io/CineWave/
   ```

---

## ✅ Co oddajecie wykładowcy przy zaliczeniu?

W formularzu *„Oddaj projekt...”* wklejacie:
1. **Link do publicznego repozytorium GitHub:** `https://github.com/TWOJ-LOGIN/CineWave`
2. **Link do gotowej działającej strony:** `https://TWOJ-LOGIN.github.io/CineWave/`
3. *(Opcjonalnie jako bonus)* **Link do dokumentacji Swagger API:** `https://TWOJ-DOKLADNY-LINK.onrender.com/docs`

> **Warto wiedzieć o darmowym planie Render.com:** Darmowy serwer API po 15 minutach braku ruchu przechodzi w tryb czuwania (*sleep*). Gdy wykładowca wejdzie na stronę jako pierwszy po przerwie, frontend automatycznie wyświetli estetyczny komunikat *„☁ Wybudzanie darmowego serwera FastAPI w chmurze...”* i po ok. 25–35 sekundach sam załaduje wszystkie filmy i recenzje bez potrzeby odświeżania strony!
