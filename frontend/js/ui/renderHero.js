/**
 * Renderowanie sekcji Hero Banner (styl Netflix + ocena społeczności Filmweb).
 * Autor warstwy Frontend: Adam Muras (nr indeksu: 93289)
 */

import { getScoreTierLabel } from "../config.js";
import { store } from "../state/store.js";
import { buildFallbackPosterDataUri, escapeHtml, resolvePosterUrl } from "../utils/helpers.js";

export function renderHero({ onOpenDetails, onToggleWatchlist }) {
  const container = document.getElementById("hero-content");
  if (!container) return;

  const items = store.featuredItems.length > 0 ? store.featuredItems : store.productions.slice(0, 3);
  if (items.length === 0) {
    container.innerHTML = "";
    return;
  }

  if (store.heroIndex >= items.length) {
    store.heroIndex = 0;
  }

  const current = items[store.heroIndex];
  const isSaved = store.watchlistIds.has(current.id);
  const accent = current.backdrop_accent || "#e50914";
  document.documentElement.style.setProperty("--hero-glow", accent);

  const typeLabel = current.media_type === "series" ? "Serial" : "Film";
  const typeClass = current.media_type === "series" ? "series" : "movie";
  const tierLabel = getScoreTierLabel(current.rating);

  container.innerHTML = `
    <article class="hero-card">
      <div class="hero-info">
        <div class="hero-meta-top">
          <span class="type-pill ${typeClass}">${typeLabel}</span>
          <span class="rating-pill-lg">★ ${current.rating.toFixed(2)} / 10 • ${escapeHtml(tierLabel)}</span>
          <span class="meta-chip">${current.year}</span>
          <span class="meta-chip">${escapeHtml(current.duration)}</span>
          <span class="meta-chip">${escapeHtml(current.age_rating)}</span>
        </div>

        <h1 class="hero-title">${escapeHtml(current.title)}</h1>
        <p class="hero-original-title">
          ${escapeHtml(current.original_title)} • Reż. ${escapeHtml(current.director)} • ${escapeHtml(current.country)}
        </p>

        ${
          current.trailer_quote
            ? `<blockquote class="hero-quote">„${escapeHtml(current.trailer_quote)}”</blockquote>`
            : ""
        }

        <p class="hero-description">${escapeHtml(current.description)}</p>

        <div class="hero-genres">
          ${current.genres
            .map((g) => `<span class="tech-pill">${escapeHtml(g)}</span>`)
            .join("")}
        </div>

        <div class="hero-actions">
          <button type="button" class="btn btn-primary btn-lg" id="hero-open-details-btn">
            ▶ Szczegóły i recenzje (${current.reviews_count})
          </button>
          <button
            type="button"
            class="btn btn-secondary btn-lg ${isSaved ? "active-watchlist" : ""}"
            id="hero-watchlist-btn"
          >
            ${isSaved ? "✓ Na Mojej liście" : "+ Dodaj do Mojej listy"}
          </button>
        </div>
      </div>

      <div class="hero-poster-showcase">
        <div class="hero-poster-frame" id="hero-poster-trigger" title="Kliknij, aby zobaczyć kartę produkcji">
          <img
            id="hero-poster-img"
            src="${escapeHtml(resolvePosterUrl(current))}"
            alt="Plakat ${escapeHtml(current.title)}"
          />
        </div>
        ${
          items.length > 1
            ? `<div class="hero-dots" role="tablist" aria-label="Przełącz wyróżnioną produkcję">
                ${items
                  .map(
                    (item, idx) => `
                  <button
                    type="button"
                    class="hero-dot ${idx === store.heroIndex ? "active" : ""}"
                    data-hero-idx="${idx}"
                    title="${escapeHtml(item.title)}"
                    aria-label="Pokaż ${escapeHtml(item.title)}"
                  ></button>
                `
                  )
                  .join("")}
              </div>`
            : ""
        }
      </div>
    </article>
  `;

  const posterImg = document.getElementById("hero-poster-img");
  if (posterImg) {
    posterImg.addEventListener(
      "error",
      () => {
        posterImg.src = buildFallbackPosterDataUri({
          title: current.title,
          subtitle: current.original_title,
          year: current.year,
          director: current.director,
          mediaType: current.media_type,
          accent: current.backdrop_accent,
        });
      },
      { once: true }
    );
  }

  document
    .getElementById("hero-open-details-btn")
    ?.addEventListener("click", () => onOpenDetails(current.id));
  document
    .getElementById("hero-poster-trigger")
    ?.addEventListener("click", () => onOpenDetails(current.id));
  document
    .getElementById("hero-watchlist-btn")
    ?.addEventListener("click", () => onToggleWatchlist(current.id));

  container.querySelectorAll("[data-hero-idx]").forEach((dot) => {
    dot.addEventListener("click", () => {
      store.heroIndex = Number(dot.dataset.heroIdx);
      renderHero({ onOpenDetails, onToggleWatchlist });
    });
  });
}
