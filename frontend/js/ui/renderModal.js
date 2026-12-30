/**
 * Modale szczegółów produkcji + formularz HTTP POST recenzji (skala 1-10 Filmweb)
 * oraz Monitor komunikacji API i planu rozbudowy na IV Semestr.
 *
 * Autor warstwy Frontend: Adam Muras (nr indeksu: 93289)
 */

import { FILMWEB_GRADE_LABELS, getScoreTierLabel } from "../config.js";
import { apiClient } from "../services/apiClient.js";
import { store } from "../state/store.js";
import {
  buildFallbackPosterDataUri,
  escapeHtml,
  formatDatePL,
  resolvePosterUrl,
} from "../utils/helpers.js";
import { showToast } from "./toast.js";

export function openModal(modalId) {
  const modal = document.getElementById(modalId);
  if (!modal) return;
  modal.classList.remove("hidden");
  document.body.style.overflow = "hidden";
}

export function closeModal(modalId) {
  const modal = document.getElementById(modalId);
  if (!modal) return;
  modal.classList.add("hidden");
  const anyVisible = document.querySelector(".modal-overlay:not(.hidden)");
  if (!anyVisible) {
    document.body.style.overflow = "";
  }
}

export async function openProductionDetailsModal(productionId, { onToggleWatchlist, onDataMutated }) {
  const body = document.getElementById("details-modal-body");
  if (!body) return;

  body.innerHTML = `<p>Pobieranie karty produkcji z API (<code>GET /api/v1/productions/${escapeHtml(
    productionId
  )}</code>)...</p>`;
  openModal("details-modal");

  try {
    const prod = await apiClient.fetchProductionDetails(productionId);
    renderDetailsContent(prod, { onToggleWatchlist, onDataMutated });
  } catch (err) {
    body.innerHTML = `<p class="gold-text">Nie udało się pobrać szczegółów: ${escapeHtml(err.message)}</p>`;
  }
}

function renderDetailsContent(prod, { onToggleWatchlist, onDataMutated }) {
  const body = document.getElementById("details-modal-body");
  if (!body) return;

  const isSaved = store.watchlistIds.has(prod.id);
  const typeLabel = prod.media_type === "series" ? "Serial" : "Film";
  let selectedRating = 9;

  body.innerHTML = `
    <div class="details-layout">
      <div class="details-poster-col">
        <img id="modal-detail-poster" src="${escapeHtml(resolvePosterUrl(prod))}" alt="${escapeHtml(prod.title)}" />
        <button
          type="button"
          id="modal-watchlist-btn"
          class="btn btn-secondary ${isSaved ? "active-watchlist" : ""}"
          style="width: 100%"
        >
          ${isSaved ? "✓ Zapisano na Mojej liście" : "+ Dodaj do Mojej listy"}
        </button>

        <div class="details-meta-table">
          <div><span>Typ:</span><strong>${typeLabel}</strong></div>
          <div><span>Rok premiery:</span><strong>${prod.year}</strong></div>
          <div><span>Czas / Sezony:</span><strong>${escapeHtml(prod.duration)}</strong></div>
          <div><span>Kraj:</span><strong>${escapeHtml(prod.country)}</strong></div>
          <div><span>Kategoria:</span><strong>${escapeHtml(prod.age_rating)}</strong></div>
        </div>
      </div>

      <div class="details-main-col">
        <span class="eyebrow-badge gold">GET /api/v1/productions/${escapeHtml(prod.id)}</span>
        <h2 id="details-modal-title" class="section-title" style="font-size: 2rem">${escapeHtml(prod.title)}</h2>
        <p class="hero-original-title" style="margin-top: 0.25rem">
          ${escapeHtml(prod.original_title)} • Reżyseria / Twórcy: <strong>${escapeHtml(prod.director)}</strong>
        </p>

        <div class="filmweb-score-banner">
          <div class="score-big">
            <strong>★ ${prod.rating.toFixed(2)}</strong>
            <span>/ 10</span>
          </div>
          <div>
            <strong>${escapeHtml(getScoreTierLabel(prod.rating))}</strong>
            <div style="font-size: 0.82rem; color: var(--text-muted)">
              Na podstawie ${prod.votes_count} ocen oraz ${prod.reviews.length} recenzji widzów
            </div>
          </div>
        </div>

        <p style="color: var(--text-secondary); margin: 0 0 1rem">${escapeHtml(prod.description)}</p>

        <div class="hero-genres">
          ${prod.genres.map((g) => `<span class="tech-pill">${escapeHtml(g)}</span>`).join("")}
        </div>

        ${
          prod.cast.length > 0
            ? `<h4 style="margin: 0.9rem 0 0.35rem; font-size: 0.9rem; color: var(--text-muted)">OBSADA GŁÓWNA</h4>
               <div class="cast-chips">
                 ${prod.cast.map((actor) => `<span class="cast-chip">${escapeHtml(actor)}</span>`).join("")}
               </div>`
            : ""
        }

        <!-- FORMULARZ HTTP POST DODAWANIA RECENZJI -->
        <div class="review-form-box">
          <span class="eyebrow-badge emerald">HTTP POST /api/v1/productions/${escapeHtml(prod.id)}/reviews</span>
          <h4>Oceń produkcję i napisz recenzję</h4>

          <form id="add-review-form" class="production-form">
            <div class="star-picker-row">
              <div class="star-buttons" id="star-picker-buttons" role="radiogroup" aria-label="Ocena 1 do 10">
                ${Array.from({ length: 10 }, (_, i) => i + 1)
                  .map(
                    (val) =>
                      `<button type="button" class="star-btn ${
                        val <= selectedRating ? "lit" : ""
                      }" data-star="${val}" aria-label="Ocena ${val}">★</button>`
                  )
                  .join("")}
              </div>
              <span id="star-grade-label" class="star-grade-label">${FILMWEB_GRADE_LABELS[selectedRating]}</span>
            </div>

            <div class="form-row two-cols">
              <div class="form-group">
                <label for="rev-author">Twój nick / podpis *</label>
                <input type="text" id="rev-author" required minlength="2" maxlength="50" placeholder="np. Adam_93289" />
              </div>
              <div class="form-group">
                <label for="rev-headline">Nagłówek opinii *</label>
                <input type="text" id="rev-headline" required minlength="3" maxlength="120" placeholder="np. Świetny klimat i reżyseria!" />
              </div>
            </div>

            <div class="form-group">
              <label for="rev-comment">Treść recenzji *</label>
              <textarea
                id="rev-comment"
                rows="3"
                required
                minlength="10"
                maxlength="1500"
                placeholder="Podziel się wrażeniami z seansu (minimum 10 znaków)..."
              ></textarea>
            </div>

            <div class="monitor-toolbar" style="margin-bottom: 0">
              <label class="checkbox-inline">
                <input type="checkbox" id="rev-spoiler" />
                <span>Uwaga: moja recenzja zawiera spojler fabularny</span>
              </label>
              <button type="submit" id="submit-review-btn" class="btn btn-gold">
                ★ Opublikuj recenzję (POST)
              </button>
            </div>
          </form>
        </div>

        <!-- LISTA RECENZJI SPOŁECZNOŚCI -->
        <h4 style="margin: 1.2rem 0 0.7rem">Recenzje społeczności (${prod.reviews.length})</h4>
        <div class="reviews-list" id="modal-reviews-list">
          ${
            prod.reviews.length === 0
              ? `<p style="color: var(--text-muted)">Brak recenzji — bądź pierwszym widzem, który oceni ten tytuł!</p>`
              : prod.reviews
                  .map(
                    (rev) => `
                  <article class="review-item">
                    <div class="review-top">
                      <div>
                        <span class="review-author">${escapeHtml(rev.author)}</span>
                        <span class="review-date">${escapeHtml(formatDatePL(rev.created_at))}</span>
                      </div>
                      <span class="rating-pill-lg">★ ${rev.rating} / 10</span>
                    </div>
                    <h5 class="review-headline">${escapeHtml(rev.headline)}</h5>
                    ${
                      rev.has_spoiler
                        ? `<div class="spoiler-mask" data-spoiler-box>
                             <span>⚠ Recenzja oznaczona jako zawierająca spojler fabularny.</span>
                             <button type="button" class="btn btn-ghost btn-sm" data-reveal-spoiler>Pokaż treść</button>
                           </div>
                           <p class="review-comment hidden">${escapeHtml(rev.comment)}</p>`
                        : `<p class="review-comment">${escapeHtml(rev.comment)}</p>`
                    }
                  </article>
                `
                  )
                  .join("")
          }
        </div>
      </div>
    </div>
  `;

  const posterImg = document.getElementById("modal-detail-poster");
  posterImg?.addEventListener(
    "error",
    () => {
      posterImg.src = buildFallbackPosterDataUri({
        title: prod.title,
        subtitle: prod.original_title,
        year: prod.year,
        director: prod.director,
        mediaType: prod.media_type,
        accent: prod.backdrop_accent,
      });
    },
    { once: true }
  );

  // Obsługa przycisku Watchlist wewnątrz modala
  document.getElementById("modal-watchlist-btn")?.addEventListener("click", async () => {
    await onToggleWatchlist(prod.id);
    const updatedSaved = store.watchlistIds.has(prod.id);
    const btn = document.getElementById("modal-watchlist-btn");
    if (btn) {
      btn.classList.toggle("active-watchlist", updatedSaved);
      btn.textContent = updatedSaved ? "✓ Zapisano na Mojej liście" : "+ Dodaj do Mojej listy";
    }
  });

  // Odsłanianie spojlerów
  body.querySelectorAll("[data-reveal-spoiler]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const mask = btn.closest("[data-spoiler-box]");
      const textParagraph = mask?.nextElementSibling;
      mask?.classList.add("hidden");
      textParagraph?.classList.remove("hidden");
    });
  });

  // Interaktywne gwiazdki 1-10
  const starButtons = body.querySelectorAll(".star-btn");
  const gradeLabel = document.getElementById("star-grade-label");
  const paintStars = (val) => {
    starButtons.forEach((b) => {
      b.classList.toggle("lit", Number(b.dataset.star) <= val);
    });
    if (gradeLabel) {
      gradeLabel.textContent = FILMWEB_GRADE_LABELS[val] || `${val}/10`;
    }
  };

  starButtons.forEach((btn) => {
    const val = Number(btn.dataset.star);
    btn.addEventListener("mouseenter", () => paintStars(val));
    btn.addEventListener("click", () => {
      selectedRating = val;
      paintStars(selectedRating);
    });
  });

  document.getElementById("star-picker-buttons")?.addEventListener("mouseleave", () => {
    paintStars(selectedRating);
  });

  // Wysłanie recenzji przez HTTP POST
  document.getElementById("add-review-form")?.addEventListener("submit", async (event) => {
    event.preventDefault();
    const submitBtn = document.getElementById("submit-review-btn");
    submitBtn.disabled = true;
    submitBtn.textContent = "Wysyłanie POST...";

    try {
      const payload = {
        author: document.getElementById("rev-author").value.trim(),
        rating: selectedRating,
        headline: document.getElementById("rev-headline").value.trim(),
        comment: document.getElementById("rev-comment").value.trim(),
        has_spoiler: document.getElementById("rev-spoiler").checked,
      };
      const res = await apiClient.createReview(prod.id, payload);
      showToast(
        `Dodano recenzję! Nowa średnia ocena tytułu: ★ ${res.updated_rating.toFixed(2)} (${res.updated_votes_count} głosów)`
      );
      await onDataMutated();
      const refreshed = await apiClient.fetchProductionDetails(prod.id);
      renderDetailsContent(refreshed, { onToggleWatchlist, onDataMutated });
    } catch (err) {
      showToast(`Błąd zapisu recenzji: ${err.message}`, "error");
      submitBtn.disabled = false;
      submitBtn.textContent = "★ Opublikuj recenzję (POST)";
    }
  });
}

/* ======================== MONITOR API & ROADMAPA SEMESTR IV ======================== */

export function renderApiMonitorLogs() {
  const list = document.getElementById("api-logs-list");
  if (!list) return;

  if (store.apiLogs.length === 0) {
    list.innerHTML = `<p style="color: var(--text-muted)">Brak zarejestrowanych zapytań HTTP.</p>`;
    return;
  }

  list.innerHTML = store.apiLogs
    .map(
      (entry) => `
      <div class="api-log-row">
        <span class="method-badge ${escapeHtml(entry.method)}">${escapeHtml(entry.method)}</span>
        <span>${escapeHtml(entry.path)}</span>
        <span class="${entry.ok ? "emerald-text" : "gold-text"}">HTTP ${escapeHtml(entry.status)}</span>
        <span style="color: var(--text-muted)">${entry.durationMs} ms • ${escapeHtml(entry.timestamp)}</span>
      </div>
    `
    )
    .join("");
}

export async function openApiMonitorModal(initialTab = "logs") {
  switchMonitorTab(initialTab);
  renderApiMonitorLogs();
  openModal("api-monitor-modal");

  if (!store.roadmap) {
    try {
      store.roadmap = await apiClient.fetchRoadmap();
    } catch {
      // Ignorujemy w trybie offline
    }
  }
  renderRoadmapPanel();
}

export function switchMonitorTab(tabName) {
  document.querySelectorAll(".monitor-tab").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.monitorTab === tabName);
  });
  document.getElementById("monitor-tab-logs")?.classList.toggle("hidden", tabName !== "logs");
  document.getElementById("monitor-tab-roadmap")?.classList.toggle("hidden", tabName !== "roadmap");
}

function renderRoadmapPanel() {
  const container = document.getElementById("roadmap-content");
  if (!container) return;

  if (!store.roadmap) {
    container.innerHTML = `<p style="color: var(--text-muted)">Uruchom serwer FastAPI, aby pobrać schemat architektury z <code>GET /api/v1/system/roadmap</code>.</p>`;
    return;
  }

  const r = store.roadmap;
  container.innerHTML = `
    <div class="roadmap-box">
      <h4>Przygotowane fundamenty w obecnej architekturze (Semestr III → Semestr IV)</h4>
      <ul>
        ${r.prepared_foundations.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}
      </ul>
    </div>

    <div class="roadmap-box">
      <h4>Planowane endpointy autoryzacji JWT i Panelu Administratora (Semestr IV)</h4>
      <ul>
        ${r.planned_semester_4_endpoints.map((ep) => `<li><code>${escapeHtml(ep)}</code></li>`).join("")}
      </ul>
    </div>

    <div class="roadmap-box">
      <h4>Docelowy schemat relacyjnej bazy danych SQL (SQLAlchemy / PostgreSQL / SQLite)</h4>
      <pre class="sql-pre">${escapeHtml(r.sql_schema_preview)}</pre>
    </div>
  `;
}
