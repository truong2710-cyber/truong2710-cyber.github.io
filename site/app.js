// Illustrative multi-rater viewer: a synthetic scan with three outlines and their average.
const cv = document.getElementById("scan"), g = cv.getContext("2d"), N = 600;
cv.width = cv.height = N;
const base = (a) => 150 + 22 * Math.sin(2 * a + 0.6) + 13 * Math.sin(3 * a + 2) + 6 * Math.cos(5 * a);
const raters = [
  [(a) => 9 * Math.sin(3 * a) + 10, "#6f8bff"],
  [(a) => 14 * Math.sin(2 * a + 2.5) - 5, "#ff5f9e"],
  [(a) => 11 * Math.cos(4 * a + 1) - 9, "#2fd0bd"],
];
const on = [true, true, true, true];

function path(c, f) {
  c.beginPath();
  for (let i = 0; i <= 180; i++) {
    const a = (i / 180) * Math.PI * 2, r = f(a);
    c[i ? "lineTo" : "moveTo"](300 + r * Math.cos(a), 300 + r * Math.sin(a));
  }
  c.closePath();
}

const scan = document.createElement("canvas");
scan.width = scan.height = N;
(() => {
  const s = scan.getContext("2d");
  let seed = 7;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  s.fillStyle = "#070c18";
  s.fillRect(0, 0, N, N);
  const blob = (x, y, r, color, blur) => {
    s.filter = `blur(${blur}px)`;
    s.fillStyle = color;
    s.beginPath();
    s.ellipse(x, y, r, r * 0.82, 0, 0, 7);
    s.fill();
  };
  blob(300, 305, 278, "#2b3445", 6);
  blob(300, 305, 250, "#1a2231", 10);
  for (let i = 0; i < 26; i++) blob(100 + rnd() * 400, 110 + rnd() * 390, 12 + rnd() * 48, `hsl(218 14% ${12 + rnd() * 22}%)`, 9);
  s.filter = "blur(7px)";
  s.fillStyle = "#7d889c";
  path(s, base);
  s.fill();
  for (let i = 0; i < 9; i++) blob(240 + rnd() * 120, 240 + rnd() * 120, 8 + rnd() * 20, "rgba(190,200,215,.28)", 8);
  s.filter = "none";
  for (let i = 0; i < 14000; i++) {
    s.fillStyle = `rgba(${rnd() < 0.5 ? "0,0,0" : "255,255,255"},.07)`;
    s.fillRect(rnd() * N, rnd() * N, 2, 2);
  }
})();

let spread = 1, target = 1, frame = 0;
let progress = matchMedia("(prefers-reduced-motion: reduce)").matches ? 1 : 0;

function draw() {
  g.drawImage(scan, 0, 0);
  g.lineJoin = g.lineCap = "round";
  const stroke = (f, color, width) => {
    path(g, f);
    g.setLineDash(progress < 1 ? [1500 * progress, 1500] : []);
    g.strokeStyle = color;
    g.lineWidth = width;
    g.stroke();
  };
  raters.forEach(([d, color], i) => on[i] && stroke((a) => base(a) + d(a) * spread, color, 3.5));
  if (on[3]) stroke((a) => base(a) + (raters.reduce((s, [d]) => s + d(a), 0) / 3) * spread, "#f2b134", 6);
}
function tick() {
  progress = Math.min(1, progress + 0.014);
  spread += (target - spread) * 0.12;
  draw();
  frame = progress < 1 || Math.abs(target - spread) > 0.005 ? requestAnimationFrame(tick) : 0;
}
const kick = () => {
  frame ||= requestAnimationFrame(tick);
};
// Moving across the image changes how strongly the raters disagree.
cv.addEventListener("pointermove", (e) => {
  const r = cv.getBoundingClientRect();
  target = ((e.clientX - r.left) / r.width) * 2.4;
  kick();
});
cv.addEventListener("pointerleave", () => {
  target = 1;
  kick();
});
document.querySelectorAll("[data-layer]").forEach((b) => {
  b.onclick = () => {
    const i = +b.dataset.layer;
    on[i] = !on[i];
    b.setAttribute("aria-pressed", on[i]);
    draw();
  };
});
draw();
kick();

document.querySelectorAll("[data-filter]").forEach((b) => {
  b.onclick = () => {
    document.querySelectorAll("[data-filter]").forEach((x) => x.setAttribute("aria-pressed", x === b));
    document.querySelectorAll(".pub").forEach((p) => (p.hidden = b.dataset.filter !== "all" && p.dataset.area !== b.dataset.filter));
  };
});
