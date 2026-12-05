// Light or dark: follow the system setting until the visitor picks one with the button in the menu.
// Loaded in <head> so the page never flashes the wrong theme.
(() => {
  const root = document.documentElement;
  const system = matchMedia("(prefers-color-scheme: dark)");
  const saved = () => {
    try { return localStorage.getItem("theme"); } catch { return null; }
  };
  let button;
  const apply = (theme) => {
    root.dataset.theme = theme;
    document.querySelector('meta[name="theme-color"]')?.setAttribute("content", theme === "dark" ? "#0b1120" : "#eef1f4");
    if (button) button.setAttribute("aria-label", `Switch to ${theme === "dark" ? "light" : "dark"} mode`);
    if (button) button.title = button.getAttribute("aria-label");
  };
  apply(saved() || (system.matches ? "dark" : "light"));
  system.addEventListener("change", () => saved() || apply(system.matches ? "dark" : "light"));
  addEventListener("storage", () => apply(saved() || (system.matches ? "dark" : "light")));
  addEventListener("DOMContentLoaded", () => {
    const nav = document.querySelector("header nav");
    if (!nav) return;
    button = document.createElement("button");
    button.type = "button";
    button.className = "theme-toggle";
    button.innerHTML = `<svg class="moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 019.5 4a8.5 8.5 0 1010.5 10.5z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg><svg class="sun" viewBox="0 0 24 24" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></g></svg>`;
    button.onclick = () => {
      const next = root.dataset.theme === "dark" ? "light" : "dark";
      try { localStorage.setItem("theme", next); } catch {}
      apply(next);
    };
    nav.append(button);
    apply(root.dataset.theme);
  });
})();
