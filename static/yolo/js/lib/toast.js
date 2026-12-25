import { find, icon } from "./dom.js";
import { prefersReducedMotion } from "./spring.js";

const VISIBLE_MS = 4000;
const MAX_TOASTS = 3;
const ICONS = { good: "check", bad: "warning" };

const hidden = () =>
  prefersReducedMotion()
    ? { opacity: 0 }
    : { opacity: 0, filter: "blur(6px)", transform: "translateY(-0.75rem) scale(0.94)" };

const shown = () =>
  prefersReducedMotion() ? { opacity: 1 } : { opacity: 1, filter: "blur(0)", transform: "none" };

const timing = { duration: 280, easing: "cubic-bezier(0.22, 1, 0.36, 1)", fill: "forwards" };

async function dismiss(toast) {
  await toast.animate([shown(), hidden()], { ...timing, duration: 200 }).finished;
  toast.remove();
}

export function showToast(message, tone = "good") {
  const region = find("#toasts");
  const toast = document.createElement("div");

  toast.className = "toast";
  toast.dataset.tone = tone;
  toast.append(icon(ICONS[tone]), message);

  while (region.children.length >= MAX_TOASTS) region.firstElementChild.remove();
  region.append(toast);

  toast.animate([hidden(), shown()], timing);
  setTimeout(() => toast.isConnected && dismiss(toast), VISIBLE_MS);
}
