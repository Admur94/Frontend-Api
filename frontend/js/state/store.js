/**
 * Centralny magazyn stanu aplikacji (Store).
 * Przygotowany również pod przechowywanie tokenu JWT i profilu użytkownika w IV semestrze.
 * Autor warstwy Frontend: Adam Muras (nr indeksu: 93289)
 */

export const store = {
  apiOnline: false,

  // Fundament pod Semestr IV (Autoryzacja JWT + RBAC User / Admin)
  demoRole: "guest",
  authToken: null,

  // Stan nawigacji i filtrów
  activeView: "discover", // 'discover' | 'movies' | 'series' | 'ranking' | 'watchlist'
  rankingFilter: "all", // 'all' | 'movie' | 'series'
  selectedGenre: "all",
  searchQuery: "",
  sortBy: "rating_desc",

  // Dane pobrane z warstwy REST API
  heroIndex: 0,
  featuredItems: [],
  productions: [],
  allRankedProductions: [],
  genres: [],
  stats: null,
  watchlistIds: new Set(),
  roadmap: null,

  // Telemetria komunikacji HTTP GET / POST
  apiLogs: [],
};

export function recordApiLog(entry) {
  store.apiLogs.unshift(entry);
  if (store.apiLogs.length > 40) {
    store.apiLogs.pop();
  }
}
