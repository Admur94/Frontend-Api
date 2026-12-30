/**
 * Główny moduł inicjalizujący aplikację frontendową CineWave.
 * Obsługuje zarówno pracę lokalną (127.0.0.1), jak i chmurową (GitHub Pages + Render.com).
 *
 * Projekt: API plus Frontend — Technologie internetowe (inż. zaoczne III, gr. 4)
 * Zespół 2:
 *   - Adam Muras   (nr indeksu: 93289)  — Warstwa Frontend
 *   - Piotr Misiak (nr indeksu: 127054) — Warstwa Backend REST API
 */

import {
  IS_LOCAL_ENV,
  getApiBaseUrl,
  getApiOrigin,
  setCustomApiOrigin,
} from "./config.js";
import { apiClient, onApiActivity } from "./services/apiClient.js";
import { store } from "./state/store.js";
import { initAddProductionModal, openAddProductionModal } from "./ui/renderAddForm.js";
import {
  renderApiCallCounter,
  renderCatalogGrid,
  renderGenreChips,
  renderRankingList,
  renderStatsStrip,
} from "./ui/renderCatalog.js";
import { renderHero } from "./ui/renderHero.js";
import {
  closeModal,
  openApiMonitorModal,
  openProductionDetailsModal,
  renderApiMonitorLogs,
  switchMonitorTab,
} from "./ui/renderModal.js";
import { showToast } from "./ui/toast.js";

let cloudRetryTimer = null;
let cloudRetryAttempts = 0;

function syncExternalApiLinks() {
  const origin = getApiOrigin();
  const swaggerLink = document.getElementById("footer-swagger-link");
  const healthLink = document.getElementById("footer-health-link");
  if (swaggerLink) swaggerLink.href = `${origin}/docs`;
  if (healthLink) healthLink.href = `${getApiBaseUrl()}/health`;
}

function showConnectionBanner(mode) {
  const offlineBanner = document.getElementById("api-offline-banner");
  const box = document.getElementById("offline-banner-box");
  const titleEl = document.getElementById("offline-banner-title");
  const descEl = document.getElementById("offline-banner-desc");
  const origin = getApiOrigin();

  if (!offlineBanner) return;

  if (mode === "hidden") {
    offlineBanner.classList.add("hidden");
    box?.classList.remove("waking-up");
    return;
  }

  offlineBanner.classList.remove("hidden");
  if (mode === "waking") {
    box?.classList.add("waking-up");
    if (titleEl) {
      titleEl.textContent = "☁ Wybudzanie darmowego serwera FastAPI w chmurze (Render.com)...";
    }
    if (descEl) {
      descEl.textContent = `Trwa łączenie z ${origin}. Darmowa instancja Render usypia po 15 minutach bezczynności — pierwsze wybudzenie zajmuje ok. 25–40 sekund. Katalog załaduje się automatycznie!`;
    }
  } else {
    box?.classList.remove("waking-up");
    if (IS_LOCAL_ENV) {
      if (titleEl) {
        titleEl.textContent = `Brak połączenia z lokalnym serwerem API (${origin})`;
      }
      if (descEl) {
        descEl.textContent =
          "Kliknij dwukrotnie plik start_project.bat w katalogu CineWave (lub uruchom python run_api.py w folderze backend/), a następnie kliknij Połącz ponownie.";
      }
    } else {
      if (titleEl) {
        titleEl.textContent = `Oczekiwanie na odpowiedź chmurowego API (${origin})`;
      }
      if (descEl) {
        descEl.textContent =
          "Jeśli dopiero wybudzasz darmowy serwer na Render.com, odczekaj kilkanaście sekund. Jeśli Twój serwis Render ma inny adres URL, kliknij przycisk ⚙ Adres API lub zaktualizuj CLOUD_API_ORIGIN w pliku frontend/js/config.js.";
      }
    }
  }
}

function updateApiStatusBadge(online, textOverride = null) {
  const dot = document.getElementById("api-status-dot");
  const label = document.getElementById("api-status-label");

  if (dot) {
    dot.className = `status-dot ${online ? "online" : "offline"}`;
  }
  if (label) {
    label.textContent = textOverride || (online ? "API Online • GET/POST" : "API Offline");
  }
  if (online) {
    showConnectionBanner("hidden");
  }
}

async function loadFilteredCatalog() {
  const params = {
    sort_by: store.sortBy,
  };

  if (store.activeView === "movies") {
    params.media_type = "movie";
  } else if (store.activeView === "series") {
    params.media_type = "series";
  } else if (store.activeView === "watchlist") {
    params.watchlist_only = true;
  }

  if (store.selectedGenre !== "all") {
    params.genre = store.selectedGenre;
  }

  if (store.searchQuery.trim() !== "") {
    params.search = store.searchQuery.trim();
  }

  store.productions = await apiClient.fetchProductions(params);
  renderCatalogGrid({
    onOpenDetails: handleOpenDetails,
    onToggleWatchlist: handleToggleWatchlist,
    onOpenAddModal: openAddProductionModal,
  });
}

async function bootstrapAllData() {
  syncExternalApiLinks();
  window.clearTimeout(cloudRetryTimer);

  // Jeśli w chmurze odpowiedź trwa > 2 s, pokaż komunikat o wybudzaniu darmowego kontenera Render
  let wakingHintTimer = null;
  if (!IS_LOCAL_ENV && !store.apiOnline) {
    wakingHintTimer = window.setTimeout(() => {
      const dot = document.getElementById("api-status-dot");
      const label = document.getElementById("api-status-label");
      if (dot) dot.className = "status-dot checking";
      if (label) label.textContent = "Wybudzanie chmury...";
      showConnectionBanner("waking");
    }, 1800);
  }

  try {
    const [health, featured, allRanked, genres, stats, watchlist] = await Promise.all([
      apiClient.fetchHealth(),
      apiClient.fetchProductions({ featured_only: true, sort_by: "rating_desc" }),
      apiClient.fetchProductions({ sort_by: "rating_desc" }),
      apiClient.fetchGenres(),
      apiClient.fetchStats(),
      apiClient.fetchWatchlist(),
    ]);

    window.clearTimeout(wakingHintTimer);
    cloudRetryAttempts = 0;

    store.featuredItems = featured;
    store.allRankedProductions = allRanked;
    store.genres = genres;
    store.stats = stats;
    store.watchlistIds = new Set(watchlist.production_ids);

    updateApiStatusBadge(true, `API Online (v${health.version})`);
    renderStatsStrip();
    renderGenreChips(handleSelectGenre);
    renderHero({
      onOpenDetails: handleOpenDetails,
      onToggleWatchlist: handleToggleWatchlist,
    });
    renderRankingList({ onOpenDetails: handleOpenDetails });

    await loadFilteredCatalog();
  } catch {
    window.clearTimeout(wakingHintTimer);

    if (!IS_LOCAL_ENV && cloudRetryAttempts < 12) {
      cloudRetryAttempts += 1;
      showConnectionBanner("waking");
      const dot = document.getElementById("api-status-dot");
      const label = document.getElementById("api-status-label");
      if (dot) dot.className = "status-dot checking";
      if (label) label.textContent = `Wybudzanie API (${cloudRetryAttempts}/12)...`;
      cloudRetryTimer = window.setTimeout(bootstrapAllData, 4000);
    } else {
      updateApiStatusBadge(false);
      showConnectionBanner("offline");
    }
  }
}

async function handleOpenDetails(productionId) {
  await openProductionDetailsModal(productionId, {
    onToggleWatchlist: handleToggleWatchlist,
    onDataMutated: bootstrapAllData,
  });
}

async function handleToggleWatchlist(productionId) {
  try {
    const result = await apiClient.toggleWatchlist(productionId);
    store.watchlistIds = new Set(result.production_ids);
    document.getElementById("nav-watchlist-count").textContent = String(result.count);

    showToast(
      result.action === "added"
        ? "Dodano tytuł do Mojej listy (HTTP POST)!"
        : "Usunięto tytuł z Mojej listy (HTTP POST).",
      "info"
    );

    renderHero({
      onOpenDetails: handleOpenDetails,
      onToggleWatchlist: handleToggleWatchlist,
    });
    renderGenreChips(handleSelectGenre);
    await loadFilteredCatalog();
  } catch (err) {
    showToast(`Błąd aktualizacji Mojej listy: ${err.message}`, "error");
  }
}

async function handleSelectGenre(genreName) {
  store.selectedGenre = genreName;
  renderGenreChips(handleSelectGenre);
  await loadFilteredCatalog();
}

function switchView(viewName) {
  store.activeView = viewName;
  store.selectedGenre = "all";

  document.querySelectorAll(".nav-tab").forEach((tab) => {
    tab.classList.toggle("active", tab.dataset.view === viewName);
  });

  const isRanking = viewName === "ranking";
  const showHero = viewName === "discover" && store.searchQuery.trim() === "";

  document.getElementById("hero-section")?.classList.toggle("hidden", !showHero);
  document.getElementById("stats-strip-section")?.classList.toggle("hidden", !showHero);
  document.getElementById("ranking-view")?.classList.toggle("hidden", !isRanking);
  document.getElementById("catalog-view")?.classList.toggle("hidden", isRanking);

  if (isRanking) {
    renderRankingList({ onOpenDetails: handleOpenDetails });
  } else {
    renderGenreChips(handleSelectGenre);
    loadFilteredCatalog();
  }
}

function handleConfigureApiOrigin() {
  const current = getApiOrigin();
  const input = window.prompt(
    "Podaj bazowy adres URL serwera FastAPI (np. https://cinewave-api.onrender.com).\nZostaw puste, aby przywrócić domyślny adres:",
    current
  );
  if (input === null) return;

  try {
    const updated = setCustomApiOrigin(input);
    cloudRetryAttempts = 0;
    syncExternalApiLinks();
    showToast(`Ustawiono adres serwera API: ${updated}`, "info");
    bootstrapAllData();
  } catch (err) {
    showToast(err.message, "error");
  }
}

function bindEvents() {
  onApiActivity(() => {
    renderApiCallCounter();
    renderApiMonitorLogs();
    if (store.apiOnline) {
      updateApiStatusBadge(true);
    }
  });

  document.querySelectorAll(".nav-tab").forEach((tab) => {
    tab.addEventListener("click", () => switchView(tab.dataset.view));
  });

  document.getElementById("brand-home-link")?.addEventListener("click", (e) => {
    e.preventDefault();
    store.selectedGenre = "all";
    store.searchQuery = "";
    const searchInput = document.getElementById("search-input");
    if (searchInput) searchInput.value = "";
    switchView("discover");
  });

  let searchTimer = null;
  document.getElementById("search-input")?.addEventListener("input", (e) => {
    store.searchQuery = e.target.value;
    if (store.activeView === "ranking") {
      // Przełączamy widok bez natychmiastowego fetch, żeby nie wysyłać podwójnego zapytania
      store.activeView = "discover";
      store.selectedGenre = "all";
      document.querySelectorAll(".nav-tab").forEach((tab) => {
        tab.classList.toggle("active", tab.dataset.view === "discover");
      });
      document.getElementById("ranking-view")?.classList.add("hidden");
      document.getElementById("catalog-view")?.classList.remove("hidden");
      renderGenreChips(handleSelectGenre);
    }
    const showHero = store.activeView === "discover" && store.searchQuery.trim() === "";
    document.getElementById("hero-section")?.classList.toggle("hidden", !showHero);
    document.getElementById("stats-strip-section")?.classList.toggle("hidden", !showHero);

    window.clearTimeout(searchTimer);
    searchTimer = window.setTimeout(() => {
      loadFilteredCatalog();
    }, 220);
  });

  document.getElementById("sort-select")?.addEventListener("change", (e) => {
    store.sortBy = e.target.value;
    loadFilteredCatalog();
  });

  document.querySelectorAll("[data-rank-type]").forEach((btn) => {
    btn.addEventListener("click", () => {
      store.rankingFilter = btn.dataset.rankType;
      document.querySelectorAll("[data-rank-type]").forEach((b) => {
        b.classList.toggle("active", b.dataset.rankType === store.rankingFilter);
      });
      renderRankingList({ onOpenDetails: handleOpenDetails });
    });
  });

  document
    .getElementById("open-add-modal-btn")
    ?.addEventListener("click", () => openAddProductionModal());

  document
    .getElementById("open-api-monitor-btn")
    ?.addEventListener("click", () => openApiMonitorModal("logs"));
  document
    .getElementById("stat-api-requests-card")
    ?.addEventListener("click", () => openApiMonitorModal("logs"));
  document
    .getElementById("footer-open-monitor-btn")
    ?.addEventListener("click", () => openApiMonitorModal("logs"));
  document
    .getElementById("footer-open-roadmap-btn")
    ?.addEventListener("click", () => openApiMonitorModal("roadmap"));

  document.querySelectorAll("[data-monitor-tab]").forEach((tab) => {
    tab.addEventListener("click", () => switchMonitorTab(tab.dataset.monitorTab));
  });

  document.getElementById("demo-role-select")?.addEventListener("change", async (e) => {
    store.demoRole = e.target.value;
    try {
      const health = await apiClient.fetchHealth();
      showToast(
        `Zmieniono kontekst sesji API na: ${health.session_context.username} (rola: ${health.session_context.role})`,
        "info"
      );
    } catch {
      // ignoruj gdy offline
    }
  });

  document.getElementById("ping-health-btn")?.addEventListener("click", async () => {
    try {
      const health = await apiClient.fetchHealth();
      showToast(`GET /api/v1/health → status: ${health.status.toUpperCase()}`);
    } catch {
      showToast("Serwer FastAPI nie odpowiada.", "error");
    }
  });

  document.getElementById("retry-api-btn")?.addEventListener("click", () => {
    cloudRetryAttempts = 0;
    bootstrapAllData();
  });
  document.getElementById("set-api-url-btn")?.addEventListener("click", handleConfigureApiOrigin);

  document.querySelectorAll("[data-close-modal]").forEach((btn) => {
    btn.addEventListener("click", () => closeModal(btn.dataset.closeModal));
  });

  document.querySelectorAll(".modal-overlay").forEach((overlay) => {
    overlay.addEventListener("click", (e) => {
      if (e.target === overlay) {
        closeModal(overlay.id);
      }
    });
  });

  document.addEventListener("cinewave:clear-filters", () => {
    store.selectedGenre = "all";
    store.searchQuery = "";
    const searchInput = document.getElementById("search-input");
    if (searchInput) searchInput.value = "";
    const showHero = store.activeView === "discover";
    document.getElementById("hero-section")?.classList.toggle("hidden", !showHero);
    document.getElementById("stats-strip-section")?.classList.toggle("hidden", !showHero);
    renderGenreChips(handleSelectGenre);
    loadFilteredCatalog();
  });

  window.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      document.querySelectorAll(".modal-overlay:not(.hidden)").forEach((m) => closeModal(m.id));
    }
  });
}

document.addEventListener("DOMContentLoaded", () => {
  bindEvents();
  initAddProductionModal({
    onProductionCreated: async (created) => {
      await bootstrapAllData();
      if (created.featured) {
        store.heroIndex = 0;
        renderHero({
          onOpenDetails: handleOpenDetails,
          onToggleWatchlist: handleToggleWatchlist,
        });
      }
    },
  });
  bootstrapAllData();
});
