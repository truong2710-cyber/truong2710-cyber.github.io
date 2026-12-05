// Home-page viewer: show or hide each rater's outline; hovering a button isolates that outline.
const scan = document.querySelector(".scan");
document.querySelectorAll("[data-layer]").forEach((button) => {
  const layer = scan.querySelector(`[data-name="${button.dataset.layer}"]`);
  button.onclick = () => {
    layer.hidden = !layer.hidden;
    button.setAttribute("aria-pressed", !layer.hidden);
  };
  if (button.dataset.layer.startsWith("rater")) {
    const focus = (on) => {
      scan.classList.toggle("focusing", on && !layer.hidden);
      layer.classList.toggle("focus", on);
    };
    button.onpointerenter = button.onfocus = () => focus(true);
    button.onpointerleave = button.onblur = () => focus(false);
  }
});

// Mark the menu link of the section being read.
const menu = [...document.querySelectorAll('header nav a[href^="#"]')];
const mark = () => {
  const line = innerHeight * 0.35;
  const atEnd = innerHeight + scrollY >= document.documentElement.scrollHeight - 2;
  const current = atEnd ? menu.at(-1) : menu.filter((a) => document.querySelector(a.hash).getBoundingClientRect().top <= line).at(-1);
  menu.forEach((a) => (a === current ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current")));
};
addEventListener("scroll", mark, { passive: true });
addEventListener("resize", mark);
mark();

document.querySelectorAll("[data-filter]").forEach((b) => {
  b.onclick = () => {
    document.querySelectorAll("[data-filter]").forEach((x) => x.setAttribute("aria-pressed", x === b));
    document.querySelectorAll(".pub").forEach((p) => (p.hidden = b.dataset.filter !== "all" && p.dataset.area !== b.dataset.filter));
  };
});
