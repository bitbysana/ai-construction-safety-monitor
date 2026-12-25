import { showToast } from "../lib/toast.js";
import { RemoteList } from "../lib/list.js";
import { find, render } from "../lib/dom.js";
import { segmented } from "../lib/segmented.js";
import { confirmAction } from "../lib/confirm.js";
import { errorMessage, post } from "../lib/api.js";

const REFRESH_MS = 30000;

const money = (value) =>
  Number(value).toLocaleString("en-US", { style: "currency", currency: "USD" });

async function markPaid(fine) {
  const accepted = await confirmAction({
    title: "Mark as paid?",
    text: `${fine.worker_name}, fine #${fine.id}, ${money(fine.amount)}. You can only undo this in the admin site.`,
    action: "Mark as paid",
  });
  if (!accepted) return;

  try {
    const { message } = await post(`/api/fines/${fine.id}/paid/`);
    showToast(message);
    list.load();
  } catch (error) {
    showToast(errorMessage(error), "bad");
  }
}

function createRow(fine) {
  const row = render("fine-row", {
    ...fine,
    number: `#${fine.id}`,
    amount: money(fine.amount),
  });
  const badge = find("[data-badge]", row);
  const button = find("[data-pay]", row);

  badge.dataset.tone = fine.is_paid ? "good" : "bad";
  badge.textContent = fine.is_paid ? "Paid" : "Unpaid";
  button.hidden = fine.is_paid;
  button.setAttribute("aria-label", `Mark fine ${fine.id} as paid`);
  button.addEventListener("click", () => markPaid(fine));
  return row;
}

const list = new RemoteList({
  key: "fines",
  url: "/api/all-fines/",
  createRow,
  emptyText: {
    title: "No fines",
    text: "A fine is added here when a recognised worker is missing a helmet, vest or glove.",
  },
});

segmented("status", (value) => list.filter("status", value));
find("[data-refresh]").addEventListener("click", () => list.load());

find('[data-filter="violation"]').addEventListener("change", (event) =>
  list.filter("violation", event.target.value),
);

setInterval(() => document.hidden || list.load(), REFRESH_MS);
list.load();
