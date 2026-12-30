/**
 * Renderowanie paska statystyk, filtrów gatunkowych, siatki kart oraz Rankingu TOP.
 * Autor warstwy Frontend: Adam Muras (nr indeksu: 93289)
 */

import { store } from "../state/store.js";
import { buildFallbackPosterDataUri, escapeHtml, resolvePosterUrl } from "../utils/helpers.js";

export function renderStatsStrip() {
  const stats = store.stats;
  if (!stats) return;

  document.getElementById("stat-total-productions").textContent = `${stats.total_productions} tytułów`;
  document.getElementById(
    "stat-split-productions"
  ).textContent = `${stats.movies_count} filmów • ${stats.series_count} seriali`;
  document.getElementById("stat-avg-rating").textContent = `★ ${stats.average_platform_rating.toFixed(2)} / 10`;
  document.getElementById("stat-total-reviews").textContent = `${stats.total_reviews} recenzji`;
  document.getElementById("stat-total-votes").textContent = `Łącznie ${stats.total_votes} oddanych ocen`;
  document.getElementById("nav-watchlist-count").textContent = String(store.watchlistIds.size);
}

export function renderApiCallCounter() {
  const el = document.getElementById("stat-api-calls");
  if (el) {
    el.textContent = `${store.apiLogs.length} zapytań`;
  }
}

export function renderGenreChips(onSelectGenre) {
  const container = document.getElementById("genre-chips");
  if (!container) return;

  // Wyliczamy liczby gatunków dla aktualnej zakładki (Filmy / Seriale / Moja lista / Wszystkie)
  let scopedItems = store.allRankedProductions;
  if (store.activeView === "movies") {
    scopedItems = scopedItems.filter((p) => p.media_type === "movie");
  } else if (store.activeView === "series") {
    scopedItems = scopedItems.filter((p) => p.media_type === "series");
  } else if (store.activeView === "watchlist") {
    scopedItems = scopedItems.filter((p) => store.watchlistIds.has(p.id));
  }

  let genreItems;
  if (store.activeView === "discover" && scopedItems.length === 0) {
    genreItems = store.genres;
  } else {
    const counts = new Map();
    scopedItems.forEach((item) => {
      (item.genres || []).forEach((g) => {
        counts.set(g, (counts.get(g) || 0) + 1);
      });
    });
    genreItems = Array.from(counts.entries())
      .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], "pl"))
      .map(([name, count]) => ({ name, count }));
  }

  const totalCount =
    store.activeView === "discover" && scopedItems.length === 0
      ? store.stats?.total_productions ?? store.productions.length
      : scopedItems.length;

  const allChip = `
    <button
      type="button"
      class="genre-chip ${store.selectedGenre === "all" ? "active" : ""}"
      data-genre="all"
    >
      Wszystkie <span class="chip-count">(${totalCount})</span>
    </button>
  `;

  const chipsHtml = genreItems
    .map(
      (g) => `
      <button
        type="button"
        class="genre-chip ${store.selectedGenre === g.name ? "active" : ""}"
        data-genre="${escapeHtml(g.name)}"
      >
        ${escapeHtml(g.name)} <span class="chip-count">(${g.count})</span>
      </button>
    `
    )
    .join("");

  container.innerHTML = allChip + chipsHtml;
  container.querySelectorAll(".genre-chip").forEach((btn) => {
    btn.addEventListener("click", () => onSelectGenre(btn.dataset.genre));
  });
}

export function renderCatalogGrid({ onOpenDetails, onToggleWatchlist, onOpenAddModal }) {
  const grid = document.getElementById("productions-grid");
  const countEl = document.getElementById("catalog-results-count");
  const titleEl = document.getElementById("catalog-title");
  if (!grid) return;

  const viewTitles = {
    discover: "Odkrywaj katalog",
    movies: "Katalog filmów",
    series: "Katalog seriali",
    watchlist: "Moja lista do obejrzenia",
  };
  if (titleEl) {
    titleEl.textContent = viewTitles[store.activeView] || "Katalog";
  }
  if (countEl) {
    countEl.textContent = `${store.productions.length} pozycji`;
  }

  if (store.productions.length === 0) {
    const hasActiveFilters =
      store.selectedGenre !== "all" || store.searchQuery.trim() !== "";
    let emptyMessage = "Brak produkcji spełniających wybrane kryteria wyszukiwania.";
    if (store.activeView === "watchlist") {
      emptyMessage =
        store.watchlistIds.size === 0
          ? "Twoja lista obserwowanych jest obecnie pusta. Kliknij ikonę zakładki (+) na dowolnym plakacie!"
          : "Żaden tytuł z Twojej listy nie pasuje do wpisanej frazy lub wybranego gatunku.";
    }
    grid.innerHTML = `
      <div class="empty-state">
        <h3>Nic tu jeszcze nie ma</h3>
        <p>${escapeHtml(emptyMessage)}</p>
        <div style="display:flex;gap:0.6rem;justify-content:center;flex-wrap:wrap">
          ${
            hasActiveFilters
              ? `<button type="button" class="btn btn-secondary" id="empty-clear-filters-btn">Wyczyść filtry</button>`
              : ""
          }
          <button type="button" class="btn btn-primary" id="empty-add-btn">+ Dodaj nową produkcję (POST)</button>
        </div>
      </div>
    `;
    document.getElementById("empty-add-btn")?.addEventListener("click", onOpenAddModal);
    if (hasActiveFilters) {
      document
        .getElementById("empty-clear-filters-btn")
        ?.addEventListener("click", () => {
          document.dispatchEvent(new CustomEvent("cinewave:clear-filters"));
        });
    }
    return;
  }

  grid.innerHTML = store.productions
    .map((item) => {
      const isSaved = store.watchlistIds.has(item.id);
      const typeLabel = item.media_type === "series" ? "Serial" : "Film";
      return `
        <article class="production-card" data-card-id="${escapeHtml(item.id)}">
          <div class="card-poster-wrap" data-open-id="${escapeHtml(item.id)}">
            <img
              class="card-poster-img"
              data-prod-id="${escapeHtml(item.id)}"
              src="${escapeHtml(resolvePosterUrl(item))}"
              alt="Plakat ${escapeHtml(item.title)}"
              loading="lazy"
            />
            <span class="card-rating-badge">★ ${item.rating.toFixed(1)}</span>
            <button
              type="button"
              class="card-watchlist-btn ${isSaved ? "saved" : ""}"
              data-watchlist-id="${escapeHtml(item.id)}"
              title="${isSaved ? "Usuń z Mojej listy" : "Dodaj do Mojej listy"}"
              aria-label="Przełącz na Mojej liście"
            >
              ${isSaved ? "✓" : "+"}
            </button>
          </div>

          <div class="card-body">
            <div class="card-meta-row">
              <span>${typeLabel} • ${item.year}</span>
              <span>${escapeHtml(item.duration)}</span>
            </div>
            <h3 class="card-title" data-open-id="${escapeHtml(item.id)}">${escapeHtml(item.title)}</h3>
            <div class="card-genres">${escapeHtml(item.genres.join(" • "))}</div>
            <div class="card-footer">
              <span>${item.votes_count} ocen • ${item.reviews_count} rec.</span>
              <button type="button" class="card-open-link" data-open-id="${escapeHtml(item.id)}">
                Oceń / Recenzje →
              </button>
            </div>
          </div>
        </article>
      `;
    })
    .join("");

  // Fallback dla ewentualnych uszkodzonych zewnętrznych adresów URL plakatów
  const byId = new Map(store.productions.map((p) => [p.id, p]));
  grid.querySelectorAll(".card-poster-img").forEach((img) => {
    img.addEventListener(
      "error",
      () => {
        const prod = byId.get(img.dataset.prodId);
        img.src = buildFallbackPosterDataUri({
          title: prod?.title,
          subtitle: prod?.original_title,
          year: prod?.year,
          director: prod?.director,
          mediaType: prod?.media_type,
          accent: prod?.backdrop_accent,
        });
      },
      { once: true }
    );
  });

  grid.querySelectorAll("[data-open-id]").forEach((el) => {
    el.addEventListener("click", () => onOpenDetails(el.dataset.openId));
  });

  grid.querySelectorAll("[data-watchlist-id]").forEach((btn) => {
    btn.addEventListener("click", (event) => {
      event.stopPropagation();
      onToggleWatchlist(btn.dataset.watchlistId);
    });
  });
}

export function renderRankingList({ onOpenDetails }) {
  const container = document.getElementById("ranking-list");
  if (!container) return;

  let ranked = [...store.allRankedProductions];
  if (store.rankingFilter !== "all") {
    ranked = ranked.filter((item) => item.media_type === store.rankingFilter);
  }
  ranked = ranked.slice(0, 10);

  container.innerHTML = ranked
    .map((item, idx) => {
      const pos = idx + 1;
      const medalClass = pos <= 3 ? `top-${pos}` : "";
      const typeLabel = item.media_type === "series" ? "Serial" : "Film";
      return `
        <div class="ranking-row" data-rank-open="${escapeHtml(item.id)}">
          <div class="rank-position ${medalClass}">#${pos}</div>
          <img
            class="rank-thumb"
            data-rank-img="${escapeHtml(item.id)}"
            src="${escapeHtml(resolvePosterUrl(item))}"
            alt="${escapeHtml(item.title)}"
          />
          <div class="rank-info">
            <h3>${escapeHtml(item.title)} <span class="index-tag">${item.year}</span></h3>
            <p>${typeLabel} • Reż. ${escapeHtml(item.director)} • ${escapeHtml(item.genres.join(", "))}</p>
          </div>
          <div class="rank-score-box">
            <span class="rank-score-num">★ ${item.rating.toFixed(2)}</span>
            <span class="rank-score-votes">${item.votes_count} głosów • ${item.reviews_count} recenzji</span>
          </div>
        </div>
      `;
    })
    .join("");

  const byId = new Map(ranked.map((p) => [p.id, p]));
  container.querySelectorAll("[data-rank-img]").forEach((img) => {
    img.addEventListener(
      "error",
      () => {
        const prod = byId.get(img.dataset.rankImg);
        img.src = buildFallbackPosterDataUri({
          title: prod?.title,
          subtitle: prod?.original_title,
          year: prod?.year,
          director: prod?.director,
          mediaType: prod?.media_type,
          accent: prod?.backdrop_accent,
        });
      },
      { once: true }
    );
  });

  container.querySelectorAll("[data-rank-open]").forEach((row) => {
    row.addEventListener("click", () => onOpenDetails(row.dataset.rankOpen));
  });
}
