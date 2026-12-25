import { find } from "./dom.js";
import { prefersReducedMotion, project, rubberband, Spring } from "./spring.js";

const DRAG_THRESHOLD = 10;
const sheet = find("#confirm");
const phone = matchMedia("(max-width: 46rem)");

const spring = new Spring(
  (offset) => {
    const height = sheet.offsetHeight || 1;
    sheet.style.transform = offset ? `translateY(${offset}px)` : "";
    sheet.style.setProperty("--scrim", Math.min(Math.max(1 - offset / height, 0), 1));
  },
  { response: 0.32 },
);

let settle = null;

const isOutside = ({ clientX, clientY }) => {
  const box = sheet.getBoundingClientRect();
  return clientY < box.top || clientY > box.bottom || clientX < box.left || clientX > box.right;
};

function open() {
  sheet.showModal();

  if (phone.matches && !prefersReducedMotion()) {
    spring.set(sheet.offsetHeight);
    spring.to(0);
    return;
  }

  const from = prefersReducedMotion() ? { opacity: 0 } : { opacity: 0, transform: "scale(0.94)" };

  spring.set(0);
  sheet.animate([from, { opacity: 1 }], {
    duration: 240,
    easing: "cubic-bezier(0.22, 1, 0.36, 1)",
  });
}

async function close(accepted, velocity = 0) {
  if (!settle) return;

  settle(accepted);
  settle = null;

  if (phone.matches && !prefersReducedMotion()) {
    await spring.to(sheet.offsetHeight, { velocity });
  } else {
    await sheet.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 140 }).finished;
  }
  if (!settle) sheet.close();
}

function enableDrag() {
  let drag = null;

  sheet.addEventListener("pointerdown", (event) => {
    if (!settle || !phone.matches || event.target.closest("button") || isOutside(event)) return;

    sheet.setPointerCapture(event.pointerId);
    drag = { start: event.clientY - spring.value, history: [], moving: spring.value !== 0 };
    if (drag.moving) spring.set(spring.value);
  });

  sheet.addEventListener("pointermove", (event) => {
    if (!drag) return;

    const offset = event.clientY - drag.start;
    if (!drag.moving && Math.abs(offset) < DRAG_THRESHOLD) return;

    if (!drag.moving) {
      drag.moving = true;
      drag.start = event.clientY;
      return;
    }

    drag.history = [...drag.history.slice(-4), { y: event.clientY, time: event.timeStamp }];
    spring.set(offset < 0 ? rubberband(offset, sheet.offsetHeight) : offset);
  });

  const release = (event) => {
    if (!drag?.moving) {
      drag = null;
      return;
    }

    const first = drag.history[0];
    const elapsed = first ? event.timeStamp - first.time : 0;
    const velocity = elapsed > 0 ? ((event.clientY - first.y) / elapsed) * 1000 : 0;
    drag = null;

    if (spring.value + project(velocity) > sheet.offsetHeight / 2) {
      close(false, velocity);
    } else {
      spring.to(0, { velocity, damping: 0.85 });
    }
  };

  sheet.addEventListener("pointerup", release);
  sheet.addEventListener("pointercancel", release);
}

export function confirmAction({ title, text, action, danger = false }) {
  const accept = find("[data-accept]", sheet);

  find("[data-title]", sheet).textContent = title;
  find("[data-text]", sheet).textContent = text;
  accept.textContent = action;
  accept.classList.toggle("button-danger", danger);

  settle?.(false);
  return new Promise((resolve) => {
    settle = resolve;
    if (sheet.open) sheet.close();
    open();
  });
}

find("[data-accept]", sheet).addEventListener("click", () => close(true));
find("[data-cancel]", sheet).addEventListener("click", () => close(false));

sheet.addEventListener("click", (event) => {
  if (event.target === sheet && isOutside(event)) close(false);
});

sheet.addEventListener("cancel", (event) => {
  event.preventDefault();
  close(false);
});

enableDrag();
