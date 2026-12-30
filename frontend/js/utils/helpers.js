/**
 * Funkcje pomocnicze UI: ochrona przed XSS, formatowanie dat oraz generator plakatów SVG.
 * Autor warstwy Frontend: Adam Muras (nr indeksu: 93289)
 */

export function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

export function formatDatePL(isoString) {
  if (!isoString) return "";
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) return isoString;
  return date.toLocaleDateString("pl-PL", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

/**
 * Dynamicznie generuje kolekcjonerski plakat SVG (Data URI) dla nowych produkcji
 * dodanych przez formularz HTTP POST bez zewnętrznego URL obrazka (lub jako fallback onerror).
 */
export function buildFallbackPosterDataUri({
  title = "Nowa produkcja",
  subtitle = "CineWave Original",
  year = "2026",
  director = "Katalog CineWave",
  mediaType = "movie",
  accent = "#e50914",
} = {}) {
  const safeTitle = escapeHtml(title.slice(0, 26)).toUpperCase();
  const safeSubtitle = escapeHtml(subtitle.slice(0, 34)).toUpperCase();
  const safeDirector = escapeHtml(director.slice(0, 32)).toUpperCase();
  const safeYear = escapeHtml(year);
  const typeLabel = mediaType === "series" ? "SERIAL • CINEWAVE" : "FILM • CINEWAVE";
  const fontSize = safeTitle.length <= 13 ? 42 : safeTitle.length <= 19 ? 33 : 26;

  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 900" width="600" height="900">
    <defs>
      <linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#111626"/>
        <stop offset="52%" stop-color="#1a1228"/>
        <stop offset="100%" stop-color="#06080e"/>
      </linearGradient>
      <radialGradient id="r" cx="50%" cy="40%" r="48%">
        <stop offset="0%" stop-color="${escapeHtml(accent)}" stop-opacity="0.52"/>
        <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
      </radialGradient>
    </defs>
    <rect width="600" height="900" fill="url(#g)"/>
    <rect width="600" height="900" fill="url(#r)"/>
    <rect x="24" y="24" width="552" height="852" rx="10" fill="none" stroke="${escapeHtml(accent)}" stroke-opacity="0.35" stroke-width="2"/>
    <circle cx="300" cy="375" r="138" fill="none" stroke="${escapeHtml(accent)}" stroke-width="3" stroke-opacity="0.72"/>
    <circle cx="300" cy="375" r="96" fill="none" stroke="#ffffff" stroke-opacity="0.22" stroke-width="1.5" stroke-dasharray="6 8"/>
    <polygon points="278,332 278,418 348,375" fill="${escapeHtml(accent)}" opacity="0.88"/>
    <text x="300" y="68" text-anchor="middle" fill="${escapeHtml(accent)}" font-family="Segoe UI, sans-serif" font-size="14" font-weight="700" letter-spacing="5">${typeLabel} • ${safeYear}</text>
    <text x="300" y="748" text-anchor="middle" fill="#f8fafc" font-family="Segoe UI, sans-serif" font-size="${fontSize}" font-weight="800" letter-spacing="2">${safeTitle}</text>
    <text x="300" y="784" text-anchor="middle" fill="${escapeHtml(accent)}" font-family="Segoe UI, sans-serif" font-size="15" font-weight="600" letter-spacing="3">${safeSubtitle}</text>
    <line x1="165" y1="808" x2="435" y2="808" stroke="#ffffff" stroke-opacity="0.16" stroke-width="1"/>
    <text x="300" y="838" text-anchor="middle" fill="#94a3b8" font-family="Segoe UI, sans-serif" font-size="13" letter-spacing="2.5">REŻ. ${safeDirector}</text>
  </svg>`;

  return `data:image/svg+xml;charset=UTF-8,${encodeURIComponent(svg)}`;
}

export function resolvePosterUrl(production) {
  const raw = production?.poster_url?.trim() || "";
  const lowered = raw.toLowerCase();
  const isSafeUrl =
    lowered.startsWith("https://") ||
    lowered.startsWith("http://") ||
    lowered.startsWith("assets/");
  if (raw && isSafeUrl) {
    return raw;
  }
  return buildFallbackPosterDataUri({
    title: production?.title,
    subtitle: production?.original_title,
    year: production?.year,
    director: production?.director,
    mediaType: production?.media_type,
    accent: production?.backdrop_accent || "#e50914",
  });
}
