/**
 * Klient HTTP do komunikacji z warstwą Backend REST API (FastAPI).
 * Obsługuje żądania HTTP GET oraz HTTP POST, mierzy czasy odpowiedzi
 * i jest przygotowany do przekazywania tokenu JWT (Bearer) w IV semestrze.
 *
 * Autor warstwy Frontend: Adam Muras (nr indeksu: 93289)
 */

import { getApiBaseUrl } from "../config.js";
import { recordApiLog, store } from "../state/store.js";

const logListeners = new Set();

export function onApiActivity(callback) {
  logListeners.add(callback);
}

function notifyActivity() {
  for (const listener of logListeners) {
    listener(store.apiLogs);
  }
}

async function request(method, endpointPath, body = null) {
  const url = `${getApiBaseUrl()}${endpointPath}`;
  const headers = {
    Accept: "application/json",
    "X-Demo-Role": store.demoRole,
  };

  // Gotowość pod autoryzację JWT w IV semestrze:
  if (store.authToken) {
    headers.Authorization = `Bearer ${store.authToken}`;
  }

  if (body !== null) {
    headers["Content-Type"] = "application/json";
  }

  const startedAt = performance.now();
  try {
    const response = await fetch(url, {
      method,
      headers,
      body: body !== null ? JSON.stringify(body) : undefined,
    });
    const durationMs = Math.round(performance.now() - startedAt);

    let data = null;
    const contentType = response.headers.get("content-type") || "";
    if (contentType.includes("application/json")) {
      data = await response.json();
    }

    recordApiLog({
      method,
      path: `/api/v1${endpointPath}`,
      status: response.status,
      ok: response.ok,
      durationMs,
      timestamp: new Date().toLocaleTimeString("pl-PL"),
    });
    store.apiOnline = true;
    notifyActivity();

    if (!response.ok) {
      const detail =
        typeof data?.detail === "string"
          ? data.detail
          : Array.isArray(data?.detail)
          ? data.detail.map((err) => err.msg).join(", ")
          : `Błąd HTTP ${response.status}`;
      throw new Error(detail);
    }

    return data;
  } catch (error) {
    const durationMs = Math.round(performance.now() - startedAt);
    if (error instanceof TypeError) {
      // Błąd sieciowy (np. wyłączony serwer FastAPI)
      store.apiOnline = false;
      recordApiLog({
        method,
        path: `/api/v1${endpointPath}`,
        status: "OFFLINE",
        ok: false,
        durationMs,
        timestamp: new Date().toLocaleTimeString("pl-PL"),
      });
      notifyActivity();
    }
    throw error;
  }
}

export const apiClient = {
  fetchHealth() {
    return request("GET", "/health");
  },

  fetchProductions(params = {}) {
    const searchParams = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== "" && value !== false) {
        searchParams.set(key, String(value));
      }
    });
    const query = searchParams.toString();
    return request("GET", `/productions${query ? `?${query}` : ""}`);
  },

  fetchProductionDetails(productionId) {
    return request("GET", `/productions/${encodeURIComponent(productionId)}`);
  },

  createProduction(payload) {
    return request("POST", "/productions", payload);
  },

  createReview(productionId, payload) {
    return request("POST", `/productions/${encodeURIComponent(productionId)}/reviews`, payload);
  },

  fetchGenres() {
    return request("GET", "/genres");
  },

  fetchStats() {
    return request("GET", "/stats");
  },

  fetchWatchlist() {
    return request("GET", "/watchlist");
  },

  toggleWatchlist(productionId) {
    return request("POST", "/watchlist/toggle", { production_id: productionId });
  },

  fetchRoadmap() {
    return request("GET", "/system/roadmap");
  },
};
