"use strict";

const directory = document.querySelector("[data-directory]");
if (directory) {
  const controls = directory.querySelector("[data-filters]");
  const filters = [...directory.querySelectorAll("[data-category-filter]")];
  const cards = [...directory.querySelectorAll("[data-note]")];
  const search = directory.querySelector("[data-search-input]");
  const empty = directory.querySelector("[data-empty]");
  const count = directory.querySelector("[data-result-count]");
  let category = "all";
  const normalize = value => value.normalize("NFKC").trim().toLowerCase();

  function updateDirectory() {
    const terms = normalize(search.value).split(/\s+/).filter(Boolean);
    let shown = 0;
    cards.forEach(card => {
      const text = normalize(card.dataset.search);
      const visible = (category === "all" || card.dataset.category === category) && terms.every(term => text.includes(term));
      card.hidden = !visible;
      if (visible) shown += 1;
    });
    filters.forEach(filter => filter.setAttribute("aria-pressed", String(filter.dataset.categoryFilter === category)));
    count.textContent = `顯示 ${shown}／${cards.length} 篇筆記`;
    empty.hidden = shown !== 0;
  }

  controls.hidden = false;
  filters.forEach(filter => filter.addEventListener("click", () => {
    category = filter.dataset.categoryFilter;
    updateDirectory();
  }));
  search.addEventListener("input", updateDirectory);
  directory.querySelector("[data-reset]").addEventListener("click", () => {
    search.value = "";
    category = "all";
    updateDirectory();
    search.focus();
  });
}

const rainTool = document.querySelector("[data-rain-tool]");
if (rainTool) {
  rainTool.hidden = false;
  const result = rainTool.querySelector("[data-rain-result]");
  const number = new Intl.NumberFormat("zh-TW", {maximumFractionDigits: 2});
  rainTool.addEventListener("submit", event => {
    event.preventDefault();
    if (!rainTool.reportValidity()) return;
    const area = rainTool.elements.area.valueAsNumber;
    const depth = rainTool.elements.depth.valueAsNumber;
    const ratio = rainTool.elements.ratio.valueAsNumber;
    if (![area, depth, ratio].every(Number.isFinite)) return;
    const volume = area * depth;
    result.textContent = `落在屋頂 ${number.format(volume)} L；估計可收集 ${number.format(volume * ratio)} L。`;
  });
}
