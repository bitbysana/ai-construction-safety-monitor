import { showToast } from "../lib/toast.js";
import { confirmAction } from "../lib/confirm.js";
import { find, findAll, render } from "../lib/dom.js";
import { errorMessage, get, post, remove } from "../lib/api.js";

const form = find("[data-worker-form]");
const picker = find("[data-photo]", form);
const photo = find('input[type="file"]', form);
const submit = find("[data-submit]", form);

const list = find("[data-list]");
const rows = find("[data-rows]", list);
const empty = find("[data-empty]", list);
const failure = find("[data-error]", list);

const initials = (name) =>
  name
    .split(/\s+/)
    .slice(0, 2)
    .map((word) => word[0])
    .join("")
    .toUpperCase();

function showPreview() {
  const [file] = photo.files;
  const image = find("img", picker);

  URL.revokeObjectURL(image.src);
  image.hidden = !file;
  if (file) image.src = URL.createObjectURL(file);
  find("[data-photo-title]", picker).textContent = file ? file.name : "Choose a face photo";
}

function showFieldError(input, message = "") {
  const error = find(`[data-error-for="${input.name}"]`, form);

  error.hidden = !message;
  error.textContent = message;
  input.setAttribute("aria-invalid", String(Boolean(message)));
  if (input === photo) picker.toggleAttribute("data-invalid", Boolean(message));
}

function validate() {
  const inputs = findAll("input", form);
  const missing = inputs.filter((input) => !input.value.trim());

  inputs.forEach((input) => {
    const message = input === photo ? "Choose a photo" : "Fill in this field";
    showFieldError(input, missing.includes(input) ? message : "");
  });

  missing[0]?.focus();
  return !missing.length;
}

async function addWorker(event) {
  event.preventDefault();
  if (!validate()) return;

  submit.disabled = true;
  submit.textContent = "Checking the photo";

  try {
    const { message, face_found: faceFound } = await post(
      "/api/workers/create/",
      new FormData(form),
    );

    form.reset();
    showPreview();
    loadWorkers();
    showToast(
      faceFound ? message : `${message}, but no face was found in the photo`,
      faceFound ? "good" : "bad",
    );
  } catch (error) {
    if (error.message === "Worker ID exists") {
      showFieldError(form.elements.worker_id, "Another worker has this ID");
    } else {
      showToast(errorMessage(error), "bad");
    }
  }

  submit.disabled = false;
  submit.textContent = "Add worker";
}

async function deleteWorker(worker) {
  const accepted = await confirmAction({
    title: `Delete ${worker.name}?`,
    text: "Their photo, logs and fines are deleted too. This cannot be undone.",
    action: "Delete",
    danger: true,
  });
  if (!accepted) return;

  try {
    const { message } = await remove(`/api/workers/${worker.id}/delete/`);
    showToast(message);
    loadWorkers();
  } catch (error) {
    showToast(errorMessage(error), "bad");
  }
}

function createRow(worker) {
  const row = render("worker-row", {
    name: worker.name,
    initials: initials(worker.name),
    details: `${worker.worker_id} · ${worker.location}`,
  });
  const button = find("[data-delete]", row);

  button.setAttribute("aria-label", `Delete ${worker.name}`);
  button.addEventListener("click", () => deleteWorker(worker));
  return row;
}

async function loadWorkers() {
  try {
    const { workers } = await get("/api/workers/");

    failure.hidden = true;
    empty.hidden = workers.length > 0;
    rows.replaceChildren(...workers.map(createRow));
    find("[data-count]", list).textContent = workers.length || "";
  } catch {
    rows.replaceChildren();
    empty.hidden = true;
    failure.hidden = false;
  }
  list.setAttribute("aria-busy", "false");
}

function enableDrop() {
  const toggle = (dragging) => (event) => {
    event.preventDefault();
    picker.toggleAttribute("data-dragging", dragging);
  };

  picker.addEventListener("dragover", toggle(true));
  picker.addEventListener("dragleave", toggle(false));
  picker.addEventListener("drop", (event) => {
    toggle(false)(event);

    if (event.dataTransfer.files.length) {
      photo.files = event.dataTransfer.files;
      photo.dispatchEvent(new Event("change"));
    }
  });
}

find("[data-empty-title]", empty).textContent = "No workers yet";

find("[data-empty-text]", empty).textContent =
  "Add a name and a clear face photo so the cameras can recognise someone.";

findAll("input", form).forEach((input) =>
  input.addEventListener("input", () => showFieldError(input)),
);

photo.addEventListener("change", () => {
  showPreview();
  showFieldError(photo);
});

form.addEventListener("submit", addWorker);
find("[data-retry]", failure).addEventListener("click", loadWorkers);

enableDrop();
loadWorkers();
