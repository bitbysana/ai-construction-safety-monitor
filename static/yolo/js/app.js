import { find } from "./lib/dom.js";

const THEMES = ["auto", "light", "dark"];
const LABELS = { auto: "System appearance", light: "Light appearance", dark: "Dark appearance" };

const root = document.documentElement;
const iconsUrl = root.dataset.icons;
const navbar = find("[data-navbar]");
const toggle = find("[data-theme-toggle]");

function applyTheme(theme) {
  if (theme === "auto") {
    delete root.dataset.theme;
    localStorage.removeItem("theme");
  } else {
    root.dataset.theme = theme;
    localStorage.setItem("theme", theme);
  }

  toggle.title = LABELS[theme];
  toggle.setAttribute("aria-label", `${LABELS[theme]}. Change appearance`);
  find("use", toggle).setAttribute("href", `${iconsUrl}#${theme}`);
}

function markScroll() {
  navbar.toggleAttribute("data-scrolled", scrollY > 4);
}

toggle.addEventListener("click", () => {
  const current = THEMES.indexOf(root.dataset.theme ?? "auto");
  applyTheme(THEMES[(current + 1) % THEMES.length]);
});

addEventListener("scroll", markScroll, { passive: true });
applyTheme(root.dataset.theme ?? "auto");
markScroll();
