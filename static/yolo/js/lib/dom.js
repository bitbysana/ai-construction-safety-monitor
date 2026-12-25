const iconsUrl = document.documentElement.dataset.icons;

export const find = (selector, root = document) => root.querySelector(selector);
export const findAll = (selector, root = document) => [...root.querySelectorAll(selector)];

export function icon(name) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  const use = document.createElementNS("http://www.w3.org/2000/svg", "use");

  svg.setAttribute("class", "icon");
  svg.setAttribute("aria-hidden", "true");
  use.setAttribute("href", `${iconsUrl}#${name}`);
  svg.append(use);
  return svg;
}

export function render(templateId, fields) {
  const element = document.getElementById(templateId).content.firstElementChild.cloneNode(true);

  findAll("[data-field]", element).forEach((node) => {
    node.textContent = fields[node.dataset.field] ?? "";
  });
  return element;
}

export function ppeChips(log) {
  return [
    ["Helmet", log.helmet],
    ["Vest", log.vest],
    ["Glove", log.glove],
  ].map(([label, status]) => {
    const worn = status === "YES";
    const chip = document.createElement("li");

    chip.className = "ppe";
    chip.dataset.worn = worn;
    chip.title = worn ? `${label} detected` : `${label} missing`;
    chip.append(icon(worn ? "check" : "cross"), label);
    return chip;
  });
}

export const isCompliant = (log) =>
  [log.helmet, log.vest, log.glove].every((item) => item === "YES");
