(() => {
  "use strict";
  const slides = [...document.querySelectorAll("[data-slide]")];
  if (!slides.length) return;
  const ui = document.querySelector("[data-controls]");
  const prev = document.querySelector("[data-prev]");
  const next = document.querySelector("[data-next]");
  const picker = document.querySelector("[data-jump]");
  const label = document.querySelector("[data-page]");
  const meter = document.querySelector("[data-progress]");
  let position = 0;
  function navigate(index, {hash = true, announce = false} = {}) {
    position = Math.min(slides.length - 1, Math.max(0, index));
    slides.forEach((slide, i) => { slide.hidden = i !== position; });
    const active = slides[position];
    prev.disabled = position === 0;
    next.disabled = position === slides.length - 1;
    picker.value = String(position);
    label.textContent = `${position + 1} / ${slides.length}`;
    meter.value = position + 1;
    if (hash && location.hash !== `#${active.id}`) history.replaceState(null, "", `#${active.id}`);
    if (announce) {
      window.scrollTo(0, 0);
      active.querySelector("h1,h2").focus({preventScroll: true});
    }
  }
  function fromHash() {
    const position = slides.findIndex(slide => `#${slide.id}` === location.hash);
    navigate(position < 0 ? 0 : position, {hash: false});
  }
  ui.hidden = false;
  fromHash();
  document.documentElement.classList.add("deck-enabled");
  prev.addEventListener("click", () => navigate(position - 1, {announce: true}));
  next.addEventListener("click", () => navigate(position + 1, {announce: true}));
  picker.addEventListener("change", () => navigate(Number(picker.value), {announce: true}));
  document.querySelectorAll("[data-begin]").forEach(button => {
    button.hidden = false;
    button.addEventListener("click", () => navigate(1, {announce: true}));
  });
  window.addEventListener("hashchange", fromHash);
  window.addEventListener("keydown", event => {
    if (event.altKey || event.ctrlKey || event.metaKey || ["INPUT", "SELECT", "TEXTAREA", "BUTTON", "SUMMARY"].includes(event.target?.tagName)) return;
    const keys = {ArrowLeft: position - 1, ArrowRight: position + 1, Home: 0, End: slides.length - 1};
    if (!Object.hasOwn(keys, event.key)) return;
    event.preventDefault();
    navigate(keys[event.key], {announce: true});
  });
})();
