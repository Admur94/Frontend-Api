/**
 * Obsługa modala formularza HTTP POST dodającego nową produkcję do katalogu API.
 * Zawiera podgląd plakatu na żywo oraz przycisk szybkiego wypełnienia danymi demonstracyjnymi.
 *
 * Autor warstwy Frontend: Adam Muras (nr indeksu: 93289)
 */

import { AVAILABLE_GENRES, DEMO_PRODUCTION_PRESETS } from "../config.js";
import { apiClient } from "../services/apiClient.js";
import { buildFallbackPosterDataUri } from "../utils/helpers.js";
import { closeModal, openModal } from "./renderModal.js";
import { showToast } from "./toast.js";

let selectedFormGenres = new Set(["Sci-Fi", "Dramat"]);
let demoPresetIndex = 0;

const MOVIE_HOURS_MINUTES_RE = /^(\d{1,2})\s*(?:godz\.?|godzin[ay]?|h)(?:\s*(\d{1,2})\s*(?:min\.?|minut[ay]?|m))?$/i;
const MOVIE_COLON_RE = /^(\d{1,2}):([0-5]\d)$/;
const MOVIE_MINUTES_ONLY_RE = /^(\d{1,4})\s*(?:min\.?|minut[ay]?|m)$/i;
const SERIES_SEASONS_RE = /^(\d{1,3})\s*sezon(?:y|ów|ow)?(?:\s*[,(]?\s*(\d{1,4})\s*(?:odc\.?|odcink(?:i|ów|ow)?)\s*\)?)?$/i;
const SERIES_MINISERIES_RE = /^miniserial\s*\(\s*(\d{1,4})\s*(?:odc\.?|odcink(?:i|ów|ow)?)\s*\)$/i;
const SERIES_EPISODES_ONLY_RE = /^(\d{1,4})\s*(?:odc\.?|odcink(?:i|ów|ow)?)$/i;

function validateDurationInput(rawValue, mediaType) {
  const value = (rawValue || "").trim();
  if (!value) {
    return "Podaj czas trwania (dla filmu) lub liczbę sezonów/odcinków (dla serialu).";
  }

  if (mediaType === "series") {
    const seasonsMatch = value.match(SERIES_SEASONS_RE);
    if (seasonsMatch) {
      const seasons = Number(seasonsMatch[1]);
      const episodes = seasonsMatch[2] !== undefined ? Number(seasonsMatch[2]) : null;
      if (seasons >= 1 && (episodes === null || episodes >= 1)) {
        return "";
      }
      return "Liczba sezonów i odcinków musi być większa od 0.";
    }

    const miniMatch = value.match(SERIES_MINISERIES_RE);
    if (miniMatch && Number(miniMatch[1]) >= 1) return "";

    const epMatch = value.match(SERIES_EPISODES_ONLY_RE);
    if (epMatch && Number(epMatch[1]) >= 1) return "";

    return "Dla serialu wpisz np. „2 sezony (16 odc.)”, „1 sezon”, „10 odc.” lub „Miniserial (5 odc.)”.";
  }

  const hmMatch = value.match(MOVIE_HOURS_MINUTES_RE);
  if (hmMatch) {
    const hours = Number(hmMatch[1]);
    const minutes = hmMatch[2] !== undefined ? Number(hmMatch[2]) : 0;
    if (hours > 24 || minutes > 59) {
      return "Podaj poprawny czas (maks. 24 godz. i 59 min).";
    }
    if (hours === 0 && minutes === 0) {
      return "Czas trwania filmu musi być większy niż 0 min.";
    }
    return "";
  }

  const colonMatch = value.match(MOVIE_COLON_RE);
  if (colonMatch) {
    const hours = Number(colonMatch[1]);
    const minutes = Number(colonMatch[2]);
    if (hours > 24) {
      return "Podaj poprawny czas (maks. 24:59).";
    }
    if (hours === 0 && minutes === 0) {
      return "Czas trwania filmu musi być większy niż 0 min.";
    }
    return "";
  }

  const minMatch = value.match(MOVIE_MINUTES_ONLY_RE);
  if (minMatch) {
    const minutes = Number(minMatch[1]);
    if (minutes >= 1 && minutes <= 1440) return "";
    return "Czas trwania w minutach musi mieścić się w zakresie 1–1440 min.";
  }

  return "Dla filmu wpisz poprawny czas, np. „2 godz. 18 min”, „125 min” lub „2:18”.";
}

function validatePosterUrl(rawValue) {
  const value = (rawValue || "").trim();
  if (!value) return "";
  const lowered = value.toLowerCase();
  if (
    lowered.startsWith("https://") ||
    lowered.startsWith("http://") ||
    lowered.startsWith("assets/")
  ) {
    return "";
  }
  return "URL plakatu musi zaczynać się od https://, http:// lub assets/ (albo zostaw pole puste).";
}

export function initAddProductionModal({ onProductionCreated }) {
  const genrePicker = document.getElementById("form-genre-picker");
  const form = document.getElementById("add-production-form");
  const fillDemoBtn = document.getElementById("fill-demo-production-btn");
  const typeSelect = document.getElementById("prod-type");
  const durationInput = document.getElementById("prod-duration");
  const posterInput = document.getElementById("prod-poster");

  posterInput?.addEventListener("input", () => {
    posterInput.setCustomValidity(validatePosterUrl(posterInput.value));
  });

  const syncDurationHint = () => {
    if (!durationInput || !typeSelect) return;
    durationInput.placeholder =
      typeSelect.value === "series" ? "np. 2 sezony (16 odc.)" : "np. 2 godz. 18 min";
    if (durationInput.value.trim()) {
      durationInput.setCustomValidity(validateDurationInput(durationInput.value, typeSelect.value));
    } else {
      durationInput.setCustomValidity("");
    }
  };

  durationInput?.addEventListener("input", () => {
    const err = durationInput.value.trim()
      ? validateDurationInput(durationInput.value, typeSelect?.value || "movie")
      : "";
    durationInput.setCustomValidity(err);
  });
  typeSelect?.addEventListener("change", syncDurationHint);
  syncDurationHint();

  const renderGenrePicker = () => {
    if (!genrePicker) return;
    genrePicker.innerHTML = AVAILABLE_GENRES.map(
      (genre) => `
        <button
          type="button"
          class="picker-chip ${selectedFormGenres.has(genre) ? "selected" : ""}"
          data-pick-genre="${genre}"
        >
          ${genre}
        </button>
      `
    ).join("");

    genrePicker.querySelectorAll("[data-pick-genre]").forEach((chip) => {
      chip.addEventListener("click", () => {
        const g = chip.dataset.pickGenre;
        if (selectedFormGenres.has(g)) {
          if (selectedFormGenres.size > 1) {
            selectedFormGenres.delete(g);
          }
        } else {
          selectedFormGenres.add(g);
        }
        renderGenrePicker();
        updateLivePosterPreview();
      });
    });
  };

  const updateLivePosterPreview = () => {
    const previewImg = document.getElementById("live-poster-preview");
    if (!previewImg) return;

    const customUrl = document.getElementById("prod-poster")?.value.trim();
    const title = document.getElementById("prod-title")?.value.trim() || "Nowy Tytuł";
    const originalTitle =
      document.getElementById("prod-original-title")?.value.trim() || "Original Title";
    const year = document.getElementById("prod-year")?.value || "2026";
    const director = document.getElementById("prod-director")?.value.trim() || "Reżyser";
    const mediaType = document.getElementById("prod-type")?.value || "movie";
    const accent = document.getElementById("prod-accent")?.value || "#e50914";

    const generated = buildFallbackPosterDataUri({
      title,
      subtitle: originalTitle,
      year,
      director,
      mediaType,
      accent,
    });

    previewImg.onerror = null;
    if (customUrl && !validatePosterUrl(customUrl)) {
      previewImg.onerror = () => {
        previewImg.onerror = null;
        previewImg.src = generated;
      };
      previewImg.src = customUrl;
    } else {
      previewImg.src = generated;
    }
  };

  renderGenrePicker();
  updateLivePosterPreview();

  [
    "prod-title",
    "prod-original-title",
    "prod-year",
    "prod-director",
    "prod-type",
    "prod-poster",
    "prod-accent",
  ].forEach((id) => {
    document.getElementById(id)?.addEventListener("input", updateLivePosterPreview);
    document.getElementById(id)?.addEventListener("change", updateLivePosterPreview);
  });

  // Szybkie wypełnienie formularza przykładem na potrzeby prezentacji
  fillDemoBtn?.addEventListener("click", () => {
    const preset = DEMO_PRODUCTION_PRESETS[demoPresetIndex % DEMO_PRODUCTION_PRESETS.length];
    demoPresetIndex += 1;

    document.getElementById("prod-title").value = preset.title;
    document.getElementById("prod-original-title").value = preset.original_title;
    document.getElementById("prod-type").value = preset.media_type;
    document.getElementById("prod-year").value = preset.year;
    document.getElementById("prod-age").value = preset.age_rating;
    document.getElementById("prod-rating").value = preset.initial_rating;
    document.getElementById("prod-director").value = preset.director;
    document.getElementById("prod-duration").value = preset.duration;
    document.getElementById("prod-country").value = preset.country;
    document.getElementById("prod-cast").value = preset.cast;
    document.getElementById("prod-poster").value = preset.poster_url;
    document.getElementById("prod-quote").value = preset.trailer_quote;
    document.getElementById("prod-accent").value = preset.backdrop_accent;
    document.getElementById("prod-featured").checked = preset.featured;
    document.getElementById("prod-description").value = preset.description;

    selectedFormGenres = new Set(preset.genres);
    if (posterInput) posterInput.setCustomValidity("");
    syncDurationHint();
    renderGenrePicker();
    updateLivePosterPreview();
    showToast(`Załadowano przykład: „${preset.title}” — kliknij Zapisz w API (HTTP POST)!`, "info");
  });

  form?.addEventListener("submit", async (event) => {
    event.preventDefault();
    const mediaType = document.getElementById("prod-type").value;
    const durationVal = document.getElementById("prod-duration").value.trim();
    const durationError = validateDurationInput(durationVal, mediaType);
    if (durationError) {
      if (durationInput) {
        durationInput.setCustomValidity(durationError);
        durationInput.reportValidity();
      }
      showToast(durationError, "error");
      return;
    }

    const posterVal = document.getElementById("prod-poster").value.trim();
    const posterError = validatePosterUrl(posterVal);
    if (posterError) {
      if (posterInput) {
        posterInput.setCustomValidity(posterError);
        posterInput.reportValidity();
      }
      showToast(posterError, "error");
      return;
    }

    const trimmedChecks = [
      ["prod-title", 1, "Tytuł polski nie może składać się z samych spacji."],
      ["prod-original-title", 1, "Tytuł oryginalny nie może składać się z samych spacji."],
      ["prod-director", 2, "Pole reżyser / twórca wymaga minimum 2 znaków."],
      ["prod-country", 2, "Pole kraj produkcji wymaga minimum 2 znaków."],
      ["prod-description", 15, "Opis fabuły wymaga minimum 15 znaków (bez samych spacji)."],
    ];
    for (const [id, minLen, msg] of trimmedChecks) {
      const el = document.getElementById(id);
      if (el && el.value.trim().length < minLen) {
        el.focus();
        showToast(msg, "error");
        return;
      }
    }

    const submitBtn = document.getElementById("submit-production-btn");
    submitBtn.disabled = true;
    submitBtn.textContent = "Wysyłanie HTTP POST...";

    try {
      const castRaw = document.getElementById("prod-cast").value;
      const payload = {
        title: document.getElementById("prod-title").value.trim(),
        original_title: document.getElementById("prod-original-title").value.trim(),
        media_type: document.getElementById("prod-type").value,
        year: Number(document.getElementById("prod-year").value),
        age_rating: document.getElementById("prod-age").value,
        initial_rating: Number(document.getElementById("prod-rating").value),
        director: document.getElementById("prod-director").value.trim(),
        duration: document.getElementById("prod-duration").value.trim(),
        country: document.getElementById("prod-country").value.trim(),
        genres: Array.from(selectedFormGenres),
        cast: castRaw
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean),
        poster_url: document.getElementById("prod-poster").value.trim(),
        trailer_quote: document.getElementById("prod-quote").value.trim(),
        backdrop_accent: document.getElementById("prod-accent").value,
        featured: document.getElementById("prod-featured").checked,
        description: document.getElementById("prod-description").value.trim(),
      };

      const created = await apiClient.createProduction(payload);
      form.reset();
      document.getElementById("prod-year").value = "2025";
      document.getElementById("prod-rating").value = "8.4";
      document.getElementById("prod-country").value = "Polska / USA";
      document.getElementById("prod-accent").value = "#e50914";
      selectedFormGenres = new Set(["Sci-Fi", "Dramat"]);
      if (posterInput) posterInput.setCustomValidity("");
      syncDurationHint();
      renderGenrePicker();
      updateLivePosterPreview();

      closeModal("add-production-modal");
      showToast(`Dodano „${created.title}” do katalogu przez HTTP POST!`);
      await onProductionCreated(created);
    } catch (err) {
      showToast(`Nie udało się dodać produkcji: ${err.message}`, "error");
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = "Zapisz w API (HTTP POST)";
    }
  });
}

export function openAddProductionModal() {
  openModal("add-production-modal");
}
