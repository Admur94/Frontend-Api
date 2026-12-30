/**
 * System powiadomień Toast potwierdzających operacje GET i POST.
 * Autor warstwy Frontend: Adam Muras (nr indeksu: 93289)
 */

export function showToast(message, type = "success") {
  const container = document.getElementById("toast-container");
  if (!container) return;

  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  toast.textContent = message;
  container.appendChild(toast);

  window.setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transform = "translateY(8px)";
    toast.style.transition = "all 200ms ease";
    window.setTimeout(() => toast.remove(), 220);
  }, 3600);
}
