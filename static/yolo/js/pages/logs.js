import { RemoteList } from "../lib/list.js";
import { segmented } from "../lib/segmented.js";
import { find, isCompliant, ppeChips, render } from "../lib/dom.js";

function createRow(log) {
  const row = render("log-row", log);
  const badge = find("[data-badge]", row);

  badge.dataset.tone = isCompliant(log) ? "good" : "bad";
  badge.textContent = isCompliant(log) ? "Equipped" : "Missing PPE";
  find("[data-ppe]", row).append(...ppeChips(log));
  return row;
}

const list = new RemoteList({
  key: "logs",
  url: "/api/all-logs/",
  createRow,
  emptyText: {
    title: "No detections yet",
    text: "Logs appear here when a camera recognises a registered worker.",
  },
});

segmented("status", (value) => list.filter("status", value));
list.load();
