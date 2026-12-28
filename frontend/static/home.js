(() => {
  const toast = document.querySelector(".hero-toast");
  const copy = document.querySelector("[data-copy]");
  let timer;

  const announce = (message) => {
    clearTimeout(timer);
    toast.textContent = message;
    timer = setTimeout(() => (toast.textContent = ""), 2500);
  };

  if (navigator.clipboard) {
    copy.hidden = false;
    copy.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(copy.dataset.copy);
        announce("Copied. Talk soon!");
      } catch {
        announce(copy.dataset.copy);
      }
    });
  }

  for (const carousel of document.querySelectorAll(".carousel")) {
    const buttons = carousel.closest("section").querySelector(".carousel-buttons");
    const update = () => {
      const end = carousel.scrollWidth - carousel.clientWidth;
      buttons.hidden = end <= 1;
      const [previous, next] = buttons.children;
      previous.setAttribute("aria-disabled", carousel.scrollLeft <= 1);
      next.setAttribute("aria-disabled", carousel.scrollLeft >= end - 1);
    };
    buttons.addEventListener("click", (event) => {
      const button = event.target.closest("button");
      if (!button || button.ariaDisabled === "true") return;
      const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
      carousel.scrollBy({
        left: button.dataset.direction * carousel.clientWidth * 0.8,
        behavior: still ? "auto" : "smooth",
      });
    });
    carousel.addEventListener("scroll", update, { passive: true });
    new ResizeObserver(update).observe(carousel);
  }

  document.documentElement.classList.add("has-shortcuts");
  document.addEventListener("keydown", (event) => {
    if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey || event.repeat) return;
    if (event.target.closest("input, textarea, select, [contenteditable]")) return;
    if (document.querySelector(":popover-open")) return;
    document.querySelector(`.hero-links [data-key="${CSS.escape(event.key.toLowerCase())}"]:not([hidden])`)?.click();
  });
})();

(() => {
  const hero = document.querySelector(".hero");
  const canvas = hero.querySelector("canvas");
  const context = canvas.getContext("2d");
  const status = hero.querySelector(".chalk-status");
  const eraser = hero.querySelector("[data-erase]");
  const sticks = [...hero.querySelectorAll("[data-chalk]")];
  const strokes = [];
  let color = "";
  let current;
  let size = "";

  const palette = (name) => getComputedStyle(hero).getPropertyValue(name).trim();

  // Seeded by position so a redraw after a resize leaves the same grain.
  const grain = (x, y, i) => {
    const n = Math.sin(x * 12.9898 + y * 78.233 + i * 37.719) * 43758.5453;
    return n - Math.floor(n);
  };

  const segment = (from, to, stroke) => {
    context.fillStyle = palette(stroke.color);
    const steps = Math.max(1, Math.ceil(Math.hypot(to[0] - from[0], to[1] - from[1]) / 1.5));
    for (let s = 0; s < steps; s++) {
      const x = from[0] + ((to[0] - from[0]) * s) / steps;
      const y = from[1] + ((to[1] - from[1]) * s) / steps;
      for (let i = 0; i < 9; i++) {
        const angle = grain(x, y, i) * Math.PI * 2;
        const radius = Math.sqrt(grain(y, x, i + 9)) * 4.5;
        const speck = 1 + grain(x, y, i + 20) * 1.4;
        context.globalAlpha = 0.35 + grain(x, y, i + 40) * 0.6;
        context.fillRect(x + Math.cos(angle) * radius, y + Math.sin(angle) * radius, speck, speck);
      }
    }
  };

  const redraw = () => {
    context.clearRect(0, 0, hero.clientWidth, hero.clientHeight);
    for (const stroke of strokes) {
      stroke.points.forEach((point, i) => i && segment(stroke.points[i - 1], point, stroke));
    }
  };

  const resize = () => {
    const next = `${hero.clientWidth}x${hero.clientHeight}`;
    if (next === size) return;
    size = next;
    const ratio = Math.min(devicePixelRatio || 1, 2);
    canvas.width = hero.clientWidth * ratio;
    canvas.height = hero.clientHeight * ratio;
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    redraw();
  };

  const report = () => {
    eraser.hidden = strokes.length === 0;
    if (strokes.length) status.textContent = `${strokes.length} uncommitted ${strokes.length === 1 ? "change" : "changes"}`;
    else status.textContent = color ? "Now draw on the page" : "Grab some chalk";
  };

  const pick = (stick) => {
    const active = Boolean(stick) && stick.getAttribute("aria-pressed") !== "true";
    color = active ? stick.dataset.chalk : "";
    for (const other of sticks) other.setAttribute("aria-pressed", String(active && other === stick));
    hero.classList.toggle("is-drawing", active);
    report();
  };

  const at = (event) => {
    const box = hero.getBoundingClientRect();
    return [event.clientX - box.left, event.clientY - box.top];
  };

  sticks.forEach((stick) => stick.addEventListener("click", () => pick(stick)));
  eraser.addEventListener("click", () => {
    strokes.length = 0;
    redraw();
    report();
    sticks[0].focus({ preventScroll: true });
  });

  hero.addEventListener("pointerdown", (event) => {
    if (!color || event.button || event.target.closest("a, button, .chalks")) return;
    const point = at(event);
    current = { color, points: [point, [point[0] + 1, point[1] + 1]] };
    strokes.push(current);
    segment(...current.points, current);
    hero.setPointerCapture(event.pointerId);
    report();
  });
  hero.addEventListener("pointermove", (event) => {
    if (!current) return;
    const point = at(event);
    segment(current.points.at(-1), point, current);
    current.points.push(point);
  });
  for (const type of ["pointerup", "pointercancel"]) hero.addEventListener(type, () => (current = undefined));
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && color) pick(null);
  });

  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", redraw);
  new ResizeObserver(resize).observe(hero);
  hero.querySelector(".chalks").hidden = false;
})();
