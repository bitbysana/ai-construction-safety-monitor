import { find } from "./dom.js";

const RETRY_DELAYS_MS = [2000, 5000, 10000, 20000];

const MESSAGES = {
  connecting: ["Connecting", "Starting the camera and the detection model."],
  stopped: ["Stopped", "Press Start to watch this camera again."],
  unavailable: ["Unavailable", "Trying again in a moment."],
  live: ["Live", ""],
};

const encoder = new TextEncoder();
const decoder = new TextDecoder();
const HEADER_END = encoder.encode("\r\n\r\n");

class StreamError extends Error {}

function append(first, second) {
  const joined = new Uint8Array(first.length + second.length);

  joined.set(first);
  joined.set(second, first.length);
  return joined;
}

function headerEnd(bytes) {
  for (let index = 0; index <= bytes.length - HEADER_END.length; index += 1) {
    if (HEADER_END.every((byte, offset) => bytes[index + offset] === byte)) {
      return index + HEADER_END.length;
    }
  }
  return -1;
}

function takeFrame(bytes) {
  const start = headerEnd(bytes);
  if (start < 0) return null;

  const header = decoder.decode(bytes.subarray(0, start));
  const end = start + Number(header.match(/content-length: (\d+)/i)?.[1]);
  if (!(bytes.length >= end)) return null;

  return { jpeg: bytes.slice(start, end), rest: bytes.slice(end) };
}

async function* readFrames(url, signal) {
  const response = await fetch(url, { signal, cache: "no-store" });

  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    throw new StreamError(data.error);
  }

  const reader = response.body.getReader();
  let bytes = new Uint8Array();

  while (true) {
    const { done, value } = await reader.read();
    if (done) return;

    bytes = append(bytes, value);
    let frame = takeFrame(bytes);

    while (frame) {
      yield frame.jpeg;
      bytes = frame.rest;
      frame = takeFrame(bytes);
    }
  }
}

export class CameraView {
  constructor(element) {
    this.attempt = 0;
    this.element = element;
    this.id = element.dataset.camera;
    this.canvas = find("canvas", element);
    this.context = this.canvas.getContext("2d");
    this.configured = !("unconfigured" in element.dataset);

    find("[data-stop]", element).addEventListener("click", () => this.stop());
    find("[data-start]", element).addEventListener("click", () => this.start());
  }

  get running() {
    return Boolean(this.request);
  }

  start() {
    this.disconnect();
    this.attempt = 0;

    if (!this.configured) {
      this.show(
        "unavailable",
        "Set ESP32_URL in the .env file and restart the server.",
        "Not set up",
      );
      return;
    }

    this.show("connecting");
    this.connect();
  }

  stop() {
    this.disconnect();
    this.show("stopped");
  }

  disconnect() {
    clearTimeout(this.timer);
    this.request?.abort();
    this.request = null;
  }

  async connect() {
    const request = new AbortController();
    let detail = "The video stopped. Trying again in a moment.";
    this.request = request;

    try {
      for await (const jpeg of readFrames(this.element.dataset.src, request.signal)) {
        await this.draw(jpeg);
        if (request.signal.aborted) return;

        this.attempt = 0;
        this.show("live");
      }
    } catch (error) {
      detail =
        error instanceof StreamError && error.message
          ? `${error.message}. Trying again in a moment.`
          : "The server did not respond. Trying again in a moment.";
    }

    if (!request.signal.aborted) this.retry(detail);
  }

  retry(detail) {
    const delay = RETRY_DELAYS_MS[Math.min(this.attempt, RETRY_DELAYS_MS.length - 1)];

    this.attempt += 1;
    this.show("unavailable", detail);
    this.timer = setTimeout(() => this.connect(), delay);
  }

  async draw(jpeg) {
    const image = await createImageBitmap(new Blob([jpeg], { type: "image/jpeg" }));

    if (this.canvas.width !== image.width || this.canvas.height !== image.height) {
      this.canvas.width = image.width;
      this.canvas.height = image.height;
    }
    this.context.drawImage(image, 0, 0);
    image.close();
  }

  show(state, detail = MESSAGES[state][1], status = MESSAGES[state][0]) {
    if (this.element.dataset.state === "live" && state === "live") return;

    this.element.dataset.state = state;
    find("[data-heading]", this.element).textContent = status;
    find("[data-detail]", this.element).textContent = detail;
    find("[data-status]", this.element).textContent = status;
    find("[data-stop]", this.element).disabled = state === "stopped" || !this.configured;
    find("[data-start]", this.element).disabled = !this.configured;
    find("[data-start-label]", this.element).textContent =
      state === "stopped" ? "Start" : "Restart";
  }
}
