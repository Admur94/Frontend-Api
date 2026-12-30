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

export function initAddProductionModal({ onProductionCreated }) {
  const genrePicker = document.getElementById("form-genre-picker");
  const form = document.getElementById("add-production-form");
  const fillDemoBtn = document.getElementById("fill-demo-production-btn");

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

    if (customUrl) {
      previewImg.onerror = () => {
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
    renderGenrePicker();
    updateLivePosterPreview();
    showToast(`Załadowano przykład: „${preset.title}” — kliknij Zapisz w API (HTTP POST)!`, "info");
  });

  form?.addEventListener("submit", async (event) => {
    event.preventDefault();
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
