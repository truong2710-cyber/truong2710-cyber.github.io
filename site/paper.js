// Copy the BibTeX entry and confirm on the button.
document.querySelectorAll("[data-copy]").forEach((button) => {
  button.addEventListener("click", async () => {
    const text = document.getElementById(button.dataset.copy).innerText;
    try {
      await navigator.clipboard.writeText(text);
      button.textContent = "Copied";
    } catch {
      button.textContent = "Select and copy";
    }
    setTimeout(() => (button.textContent = "Copy"), 2000);
  });
});

// Figure viewer: opens figures over a blurred page instead of a new tab.
const links = [...document.querySelectorAll("a.zoomable")];
if (links.length) {
  const box = document.createElement("dialog");
  box.className = "viewer-box";
  box.tabIndex = -1;
  box.setAttribute("aria-label", "Figure viewer");
  box.innerHTML = `
    <div class="vb-bar">
      <p class="vb-name"></p>
      <span class="vb-count"></span>
      <a class="vb-pdf" target="_blank" rel="noopener">Vector PDF</a>
      <button type="button" class="vb-close" aria-label="Close"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/></svg></button>
    </div>
    <div class="vb-stage"><img alt=""></div>
    <p class="vb-caption"></p>
    <button type="button" class="vb-nav vb-prev" aria-label="Previous figure"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
    <button type="button" class="vb-nav vb-next" aria-label="Next figure"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg></button>`;
  document.body.append(box);
  const img = box.querySelector("img");
  const stage = box.querySelector(".vb-stage");
  const pdf = box.querySelector(".vb-pdf");
  let current = 0;

  function show(i) {
    current = (i + links.length) % links.length;
    const link = links[current];
    const figure = link.closest("figure");
    stage.classList.remove("actual");
    img.style.width = "";
    img.src = link.href;
    img.alt = link.querySelector("img").alt;
    box.querySelector(".vb-name").textContent = link.dataset.name;
    box.querySelector(".vb-count").textContent = `${current + 1} of ${links.length}`;
    box.querySelector(".vb-caption").textContent = figure.querySelector("figcaption").firstChild.nextSibling.textContent.trim();
    pdf.hidden = !link.dataset.pdf;
    if (link.dataset.pdf) pdf.href = link.dataset.pdf;
  }

  links.forEach((link, i) =>
    link.addEventListener("click", (event) => {
      event.preventDefault();
      show(i);
      box.showModal();
      box.focus();
      document.documentElement.classList.add("viewer-open");
    }),
  );
  box.addEventListener("close", () => {
    document.documentElement.classList.remove("viewer-open");
    links[current].focus();
  });
  box.querySelector(".vb-close").addEventListener("click", () => box.close());
  box.querySelector(".vb-prev").addEventListener("click", () => show(current - 1));
  box.querySelector(".vb-next").addEventListener("click", () => show(current + 1));
  // Clicking the image switches between fitting the screen and a 2.5x close-up (scroll or drag to pan).
  img.addEventListener("click", (event) => {
    const fitted = !stage.classList.contains("actual");
    const rect = img.getBoundingClientRect();
    const fx = (event.clientX - rect.left) / rect.width;
    const fy = (event.clientY - rect.top) / rect.height;
    img.style.width = fitted ? `${Math.min(rect.width * 2.5, img.naturalWidth)}px` : "";
    stage.classList.toggle("actual", fitted);
    if (fitted) {
      stage.scrollLeft = fx * stage.scrollWidth - stage.clientWidth / 2;
      stage.scrollTop = fy * stage.scrollHeight - stage.clientHeight / 2;
    }
  });
  // Clicking the blurred area around the figure closes the viewer.
  box.addEventListener("click", (event) => {
    if (event.target === box || event.target === stage) box.close();
  });
  box.addEventListener("keydown", (event) => {
    if (event.key === "ArrowRight") show(current + 1);
    if (event.key === "ArrowLeft") show(current - 1);
  });
}
