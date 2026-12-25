import { get } from "./api.js";
import { find, findAll, icon } from "./dom.js";

const PAGES_AROUND = 1;
const SKELETON_ROWS = 6;
const SEARCH_DELAY_MS = 200;

function skeletonRows(columns) {
  return Array.from({ length: SKELETON_ROWS }, (_, index) => {
    const row = document.createElement("tr");

    row.innerHTML = `<td><span class="skeleton"></span></td>`.repeat(columns);
    row.style.setProperty("--width", `${50 + ((index * 17) % 40)}%`);
    return row;
  });
}

function visiblePages(page, total) {
  const pages = new Set([1, total]);

  for (let number = page - PAGES_AROUND; number <= page + PAGES_AROUND; number += 1) {
    if (number > 1 && number < total) pages.add(number);
  }
  return [...pages].sort((first, second) => first - second);
}

function pageButton(content, label, page, disabled = false) {
  const button = document.createElement("button");

  button.type = "button";
  button.disabled = disabled;
  button.dataset.page = page;
  button.setAttribute("aria-label", label);
  button.append(content);
  return button;
}

function paginationItems(page, total) {
  if (total <= 1) return [];

  const items = [pageButton(icon("left"), "Previous page", page - 1, page === 1)];

  visiblePages(page, total).forEach((number, index, pages) => {
    if (index && number - pages[index - 1] > 1) {
      const gap = document.createElement("span");
      gap.textContent = "…";
      items.push(gap);
    }

    const button = pageButton(String(number), `Page ${number}`, number);
    if (number === page) button.setAttribute("aria-current", "page");
    items.push(button);
  });

  items.push(pageButton(icon("right"), "Next page", page + 1, page === total));
  return items;
}

export class RemoteList {
  constructor({ url, key, createRow, emptyText }) {
    this.url = url;
    this.key = key;
    this.page = 1;
    this.filters = {};
    this.createRow = createRow;
    this.emptyText = emptyText;

    this.root = find("[data-list]");
    this.rows = find("[data-rows]", this.root);
    this.table = find("[data-table]", this.root);
    this.empty = find("[data-empty]", this.root);
    this.error = find("[data-error]", this.root);
    this.pagination = find("[data-pagination]", this.root);

    find("[data-retry]", this.root).addEventListener("click", () => this.load());
    this.pagination.addEventListener("click", (event) => this.changePage(event));
    this.rows.replaceChildren(...skeletonRows(findAll("th", this.table).length));
    this.bindSearch();
  }

  bindSearch() {
    let timer = null;

    find("[data-search]", this.root).addEventListener("input", (event) => {
      clearTimeout(timer);
      timer = setTimeout(() => this.filter("search", event.target.value.trim()), SEARCH_DELAY_MS);
    });
  }

  filter(name, value) {
    this.page = 1;
    this.filters[name] = value;
    return this.load();
  }

  changePage(event) {
    const button = event.target.closest("[data-page]");
    if (!button) return;

    this.page = Number(button.dataset.page);
    this.load();
    this.root.scrollIntoView({ block: "nearest" });
  }

  async load() {
    this.request?.abort();
    this.request = new AbortController();
    this.root.dataset.refreshing = "";

    try {
      const { signal } = this.request;
      const data = await get(this.url, { page: this.page, ...this.filters }, signal);
      this.show(data);
    } catch (error) {
      if (error.name === "AbortError") return;
      this.fail();
    }

    this.root.setAttribute("aria-busy", "false");
    delete this.root.dataset.refreshing;
  }

  show(data) {
    const items = data[this.key];
    const filtered = Object.values(this.filters).some(Boolean);

    this.page = data.page;
    this.error.hidden = true;
    this.table.hidden = !items.length;
    this.empty.hidden = items.length > 0;
    this.rows.replaceChildren(...items.map(this.createRow));
    this.pagination.replaceChildren(...paginationItems(data.page, data.total_pages));

    find("[data-empty-title]", this.empty).textContent = filtered
      ? "Nothing matches"
      : this.emptyText.title;
    find("[data-empty-text]", this.empty).textContent = filtered
      ? "Change the search or the filters to see more."
      : this.emptyText.text;

    this.showSummary(data.summary);
  }

  showSummary(summary) {
    findAll("[data-stat]").forEach((node) => {
      const value = Number(summary[node.dataset.stat]);

      node.textContent =
        "money" in node.dataset
          ? value.toLocaleString("en-US", { style: "currency", currency: "USD" })
          : value.toLocaleString("en-US");
    });
  }

  fail() {
    this.table.hidden = true;
    this.empty.hidden = true;
    this.error.hidden = false;
    this.pagination.replaceChildren();
  }
}
