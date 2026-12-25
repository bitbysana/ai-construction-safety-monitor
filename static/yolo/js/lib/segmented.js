import { Spring } from "./spring.js";
import { find, findAll } from "./dom.js";

export function segmented(name, onChange) {
  const control = find(`[data-segmented="${name}"]`);
  const buttons = findAll("button", control);
  const thumb = document.createElement("span");

  const left = new Spring((value) => (thumb.style.transform = `translateX(${value}px)`));
  const width = new Spring((value) => (thumb.style.width = `${value}px`));
  const selected = () => buttons.find((button) => button.getAttribute("aria-pressed") === "true");

  const place = () => {
    left.set(selected().offsetLeft);
    width.set(selected().offsetWidth);
  };

  const select = (button) => {
    if (button === selected()) return;

    buttons.forEach((item) => item.setAttribute("aria-pressed", String(item === button)));
    left.to(button.offsetLeft);
    width.to(button.offsetWidth);
    onChange(button.value);
  };

  thumb.className = "segmented-thumb";
  control.prepend(thumb);
  new ResizeObserver(place).observe(control);
  buttons.forEach((button) => button.addEventListener("click", () => select(button)));
  place();
}
