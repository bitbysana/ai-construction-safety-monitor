import { get } from "../lib/api.js";
import { showToast } from "../lib/toast.js";
import { CameraView } from "../lib/camera.js";
import { segmented } from "../lib/segmented.js";
import { find, findAll, isCompliant, ppeChips, render } from "../lib/dom.js";

const POLL_MS = 2000;
const FEED_LENGTH = 12;
const ALERT_EVERY_MS = 30000;

const feed = find("[data-feed]");
const cameraArea = find("[data-cameras]");
const fullscreen = find("[data-fullscreen]");
const cameras = findAll("[data-camera]").map((element) => new CameraView(element));

const alerted = new Map();
let lastId = null;

function showCameras(view) {
  cameras.forEach((camera) => {
    const visible = view === "both" || view === camera.id;
    camera.element.hidden = !visible;

    if (!visible) camera.stop();
    else if (!camera.running) camera.start();
  });
}

function createItem(log) {
  const item = render("feed-item", { ...log, timestamp: log.timestamp.split(" ").pop() });
  find("[data-ppe]", item).append(...ppeChips(log));
  return item;
}

function alertViolation(log) {
  const last = alerted.get(log.worker_id) ?? -Infinity;
  if (isCompliant(log) || performance.now() - last < ALERT_EVERY_MS) return;

  const missing = ["helmet", "vest", "glove"].filter((item) => log[item] !== "YES");
  alerted.set(log.worker_id, performance.now());
  showToast(`${log.worker_name}: no ${missing.join(", ")}`, "bad");
}

function addToFeed(logs) {
  feed.prepend(...logs.map(createItem));
  while (feed.children.length > FEED_LENGTH) feed.lastElementChild.remove();
  find("[data-feed-empty]").hidden = feed.children.length > 0;
}

async function updateFeed() {
  if (lastId === null) {
    const { logs } = await get("/api/all-logs/");

    lastId = Math.max(0, ...logs.map((log) => log.id));
    addToFeed(logs.slice(0, FEED_LENGTH));
    return;
  }

  const { logs } = await get("/api/detection-log-feed/", { last_id: lastId });
  if (!logs.length) return;

  lastId = logs.at(-1).id;
  logs.forEach(alertViolation);
  addToFeed(logs.reverse());
}

async function poll() {
  try {
    if (!document.hidden) await updateFeed();
    find("[data-feed-error]").hidden = true;
  } catch {
    find("[data-feed-error]").hidden = false;
  }
  setTimeout(poll, POLL_MS);
}

function toggleFullscreen() {
  if (document.fullscreenElement) document.exitFullscreen();
  else cameraArea.requestFullscreen();
}

segmented("view", showCameras);
fullscreen.hidden = !document.fullscreenEnabled;
fullscreen.addEventListener("click", toggleFullscreen);

showCameras("both");
poll();
