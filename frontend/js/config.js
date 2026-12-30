/**
 * Konfiguracja warstwy Frontend platformy CineWave (Tryb Lokalny + Chmura GitHub Pages / Render.com).
 * Autor warstwy Frontend: Adam Muras (nr indeksu: 93289)
 */

/** Adres lokalnego serwera FastAPI używany podczas pracy na własnym komputerze */
export const LOCAL_API_ORIGIN = "http://127.0.0.1:8000";

/**
 * Adres chmurowego serwera FastAPI na Render.com (używany automatycznie po otwarciu strony z GitHub Pages).
 * WAŻNE: Po wdrożeniu backendu na Render.com wklej tutaj swój dokładny adres usługi (bez ukośnika na końcu):
 */
export const CLOUD_API_ORIGIN = "https://cinewave-api-213e.onrender.com";

const STORAGE_KEY_CUSTOM_API = "cinewave_custom_api_origin";

export const IS_LOCAL_ENV =
  window.location.protocol === "file:" ||
  window.location.hostname === "127.0.0.1" ||
  window.location.hostname === "localhost";

function normalizeOrigin(rawUrl) {
  if (!rawUrl) return "";
  return rawUrl
    .trim()
    .replace(/\/api\/v1\/?$/i, "")
    .replace(/\/+$/, "");
}

// Pozwala przekazać adres API także w linku, np. ?api=https://cinewave-xyz.onrender.com
const urlParamApi = new URLSearchParams(window.location.search).get("api");
if (urlParamApi) {
  const cleaned = normalizeOrigin(urlParamApi);
  if (cleaned.startsWith("http://") || cleaned.startsWith("https://")) {
    try {
      window.localStorage.setItem(STORAGE_KEY_CUSTOM_API, cleaned);
    } catch {
      // ignoruj w trybie prywatnym bez dostępu do localStorage
    }
  }
}

export function getApiOrigin() {
  try {
    const saved = window.localStorage.getItem(STORAGE_KEY_CUSTOM_API);
    if (saved) return normalizeOrigin(saved);
  } catch {
    // ignoruj brak localStorage
  }
  return IS_LOCAL_ENV ? LOCAL_API_ORIGIN : CLOUD_API_ORIGIN;
}

export function getApiBaseUrl() {
  return `${getApiOrigin()}/api/v1`;
}

export function setCustomApiOrigin(newUrl) {
  const cleaned = normalizeOrigin(newUrl);
  if (
    cleaned &&
    !(cleaned.startsWith("http://") || cleaned.startsWith("https://"))
  ) {
    throw new Error("Adres API musi zaczynać się od http:// lub https://.");
  }
  try {
    if (!cleaned) {
      window.localStorage.removeItem(STORAGE_KEY_CUSTOM_API);
    } else {
      window.localStorage.setItem(STORAGE_KEY_CUSTOM_API, cleaned);
    }
  } catch {
    // ignoruj
  }
  return getApiOrigin();
}

export const API_BASE_URL = getApiBaseUrl();

/** Skala słowna ocen 1-10 inspirowana serwisem Filmweb */
export const FILMWEB_GRADE_LABELS = {
  1: "1/10 — Nieporozumienie",
  2: "2/10 — Bardzo zły",
  3: "3/10 — Słaby",
  4: "4/10 — Ujdzie",
  5: "5/10 — Średni",
  6: "6/10 — Niezły",
  7: "7/10 — Dobry",
  8: "8/10 — Bardzo dobry",
  9: "9/10 — Rewelacyjny",
  10: "10/10 — Arcydzieło!",
};

export function getScoreTierLabel(score) {
  if (score >= 9.0) return "Arcydzieło społeczności";
  if (score >= 8.5) return "Rewelacyjny";
  if (score >= 7.5) return "Bardzo dobry";
  if (score >= 6.5) return "Dobry";
  if (score >= 5.0) return "Średni";
  return "Kontrowersyjny";
}

export const AVAILABLE_GENRES = [
  "Sci-Fi",
  "Dramat",
  "Komedia",
  "Kryminał",
  "Thriller",
  "Akcja",
  "Animacja",
  "Fantasy",
  "Historyczny",
  "Biograficzny",
  "Przygodowy",
  "Tajemnica",
  "Horror",
];

/** Gotowe przykłady ułatwiające szybką demonstrację żądania HTTP POST na obronie projektu */
export const DEMO_PRODUCTION_PRESETS = [
  {
    title: "Zimna wojna",
    original_title: "Cold War",
    media_type: "movie",
    year: 2018,
    age_rating: "16+",
    initial_rating: 8.3,
    director: "Paweł Pawlikowski",
    duration: "1 godz. 28 min",
    country: "Polska / Francja / Wielka Brytania",
    genres: ["Dramat", "Historyczny"],
    cast: "Joanna Kulig, Tomasz Kot, Borys Szyc, Agata Kulesza",
    poster_url: "",
    trailer_quote: "Historia wielkiej i trudnej miłości dwojga ludzi po obu stronach żelaznej kurtyny.",
    backdrop_accent: "#38bdf8",
    featured: true,
    description:
      "Lata 50. i 60. XX wieku. Wiktor, pianista i dyrygent zespołu ludowego Mazurek, zakochuje się w utalentowanej i charyzmatycznej Zuli. Ich burzliwa relacja rozgrywa się między stalinowską Polską, Berlinem a paryskimi klubami jazzowymi.",
  },
  {
    title: "Wiedźmin: Zmora Wilka",
    original_title: "The Witcher: Nightmare of the Wolf",
    media_type: "movie",
    year: 2021,
    age_rating: "16+",
    initial_rating: 8.1,
    director: "Kwang Il Han",
    duration: "1 godz. 23 min",
    country: "USA / Polska / Korea Płd.",
    genres: ["Animacja", "Fantasy", "Akcja"],
    cast: "Theo James, Lara Pulver, Graham McTavish, Mary McDonnell",
    poster_url: "",
    trailer_quote: "Zanim pojawił się Geralt z Rivii, szlakiem kroczył młody Vesemir.",
    backdrop_accent: "#f59e0b",
    featured: false,
    description:
      "Zanim został mentorem Geralta, młody i zuchwały wiedźmin Vesemir uciekł od życia w ubóstwie, by polować na potwory za złoto. Gdy na Kontynencie pojawia się nowe zagrożenie, musi zmierzyć się z demonami przeszłości.",
  },
  {
    title: "Severance (Rozdzielenie)",
    original_title: "Severance",
    media_type: "series",
    year: 2022,
    age_rating: "16+",
    initial_rating: 8.8,
    director: "Ben Stiller, Dan Erickson",
    duration: "2 sezony (19 odc.)",
    country: "USA",
    genres: ["Sci-Fi", "Thriller", "Tajemnica"],
    cast: "Adam Scott, Britt Lower, John Turturro, Patricia Arquette",
    poster_url: "",
    trailer_quote: "Twoje wspomnienia z pracy i z życia prywatnego zostają chirurgicznie rozdzielone.",
    backdrop_accent: "#10b981",
    featured: true,
    description:
      "Mark zarządza zespołem pracowników biurowych w korporacji Lumon Industries, którzy poddali się zabiegowi chirurgicznego rozdzielenia wspomnień służbowych od prywatnych. Tajemnicze pojawienie się dawnego kolegi uruchamia lawinę pytań.",
  },
];
