const map = document.querySelector(".map");
const walker = map.querySelector(".walker");
const stops = [...map.querySelectorAll("[data-stop]")];
const sheet = document.querySelector(".sheet");
const slot = sheet.querySelector("[data-sheet]");
const steps = [...sheet.querySelectorAll("[data-step]")];
const full = document.querySelector("#full");
const fullButton = document.querySelector("[data-full]");
const result = document.querySelector("[data-skill-result]");
const still = matchMedia("(prefers-reduced-motion: reduce)");
const slugOf = (stop) => stop.hash.slice(1);
const storyOf = (stop) => document.getElementById(slugOf(stop));

let current = 0;
let along = null;
let trip = 0;
let opener = null;

function road() {
  const svg = [...map.querySelectorAll(".map-road")].find((road) => getComputedStyle(road).display !== "none");
  return { path: svg.querySelector("path"), width: svg.viewBox.baseVal.width, height: svg.viewBox.baseVal.height };
}

function distanceTo(stop, { path, width }) {
  const frame = map.getBoundingClientRect();
  const badge = stop.querySelector("img").getBoundingClientRect();
  const x = ((badge.x + badge.width / 2 - frame.x) / frame.width) * width;
  const y = ((badge.y + badge.height / 2 - frame.y) / frame.width) * width;
  let best = { gap: Infinity, at: 0 };
  for (let at = 0; at <= path.getTotalLength(); at += 6) {
    const point = path.getPointAtLength(at);
    const gap = Math.hypot(point.x - x, point.y - y);
    if (gap < best.gap) best = { gap, at };
  }
  return best.at;
}

function stand(at, { path, width, height }) {
  const point = path.getPointAtLength(at);
  const lift = width > 400 ? 50 : 34;
  const x = Math.min(point.x + lift, width - 26);
  walker.style.left = `${(x / width) * 100}%`;
  walker.style.top = `${((point.y - lift) / height) * 100}%`;
}

function walkTo(index) {
  const way = road();
  const from = along ?? distanceTo(stops[current], way);
  const to = distanceTo(stops[index], way);
  current = index;
  along = to;
  const mine = ++trip;
  if (still.matches || from === to) {
    stand(to, way);
    return Promise.resolve();
  }
  const time = Math.min(500, 200 + Math.abs(to - from) / 3);
  const start = performance.now();
  return new Promise((arrive) => {
    // A timer, not the last frame, ends the trip: a hidden tab stops drawing frames.
    setTimeout(() => {
      if (mine === trip) {
        stand(to, way);
        walker.style.rotate = "";
      }
      arrive();
    }, time);
    requestAnimationFrame(function frame(now) {
      const part = Math.min(1, Math.max(0, (now - start) / time));
      if (mine !== trip || part === 1) return;
      const eased = part * part * (3 - 2 * part);
      stand(from + (to - from) * eased, way);
      walker.style.rotate = `${Math.sin(part * Math.PI * 6) * 9}deg`;
      requestAnimationFrame(frame);
    });
  });
}

function fill(index, turn = 0) {
  const story = storyOf(stops[index]).cloneNode(true);
  story.removeAttribute("id");
  const title = story.querySelector("h3");
  title.id = "sheet-title";
  title.tabIndex = -1;
  story.style.setProperty("--turn", turn);
  slot.replaceChildren(story);
  sheet.scrollTop = 0;
  steps.forEach((button) => {
    const step = Number(button.dataset.step);
    const next = stops[index + step];
    button.setAttribute("aria-disabled", String(!next));
    button.tabIndex = next ? 0 : -1;
    button.textContent = next ? (step < 0 ? "← " : "") + storyOf(next).dataset.name + (step > 0 ? " →" : "") : "";
  });
  history.replaceState(null, "", `#${slugOf(stops[index])}`);
  title.focus({ preventScroll: true });
}

async function open(index, from = stops[index]) {
  const arrived = walkTo(index);
  const mine = trip;
  await arrived;
  if (mine !== trip || sheet.open) return;
  const badge = stops[index].querySelector("img").getBoundingClientRect();
  sheet.style.setProperty("--from-x", `${badge.x + badge.width / 2 - innerWidth / 2}px`);
  sheet.style.setProperty("--from-y", `${badge.y + badge.height / 2 - innerHeight / 2}px`);
  opener = { index, from };
  sheet.showModal();
  fill(index);
}

function step(by) {
  const index = current + by;
  if (!stops[index]) return;
  walkTo(index);
  fill(index, by);
}

stops.forEach((stop, index) => {
  stop.setAttribute("aria-haspopup", "dialog");
  stop.addEventListener("click", (event) => {
    if (event.metaKey || event.ctrlKey || event.shiftKey) return;
    event.preventDefault();
    open(index);
  });
});

steps.forEach((button) => button.addEventListener("click", () => step(Number(button.dataset.step))));
sheet.querySelector("[data-close]").addEventListener("click", () => sheet.close());
sheet.addEventListener("click", (event) => {
  if (event.target === sheet) sheet.close();
});
sheet.addEventListener("keydown", (event) => {
  if (event.altKey || event.metaKey || event.ctrlKey) return;
  if (event.key === "ArrowRight") step(1);
  if (event.key === "ArrowLeft") step(-1);
});
sheet.addEventListener("close", () => {
  history.replaceState(null, "", location.pathname + location.search);
  (opener.index === current ? opener.from : stops[current]).focus();
});

const picks = [...document.querySelectorAll("[data-skill]")];

function pick(button) {
  const on = button.getAttribute("aria-pressed") !== "true";
  picks.forEach((other) => other.setAttribute("aria-pressed", String(on && other === button)));
  map.toggleAttribute("data-picking", on);
  result.replaceChildren();
  stops.forEach((stop, index) => {
    const story = storyOf(stop);
    const lit = on && (story.dataset.used || "").split("|").includes(button.dataset.skill);
    stop.parentElement.classList.toggle("is-lit", lit);
    if (!lit) return;
    const link = document.createElement("a");
    const icon = stop.querySelector("img").cloneNode();
    link.href = stop.hash;
    link.append(icon, story.dataset.name);
    link.addEventListener("click", (event) => {
      event.preventDefault();
      open(index, link);
    });
    result.append(link);
  });
}

picks.forEach((button) => button.addEventListener("click", () => pick(button)));

fullButton.addEventListener("click", () => {
  const shown = full.classList.toggle("is-open");
  fullButton.setAttribute("aria-expanded", String(shown));
  fullButton.textContent = shown ? "Hide the one-page version" : "Read it all on one page";
  if (shown) full.scrollIntoView({ behavior: still.matches ? "auto" : "smooth" });
});
document.querySelector("[data-print]").addEventListener("click", () => window.print());

function openLinked() {
  const index = stops.findIndex((stop) => stop.hash === location.hash);
  if (index < 0 || full.classList.contains("is-open")) return;
  if (sheet.open) {
    walkTo(index);
    fill(index);
  } else {
    open(index);
  }
}

let narrow = road().width;
addEventListener("resize", () => {
  const way = road();
  if (way.width === narrow) return;
  narrow = way.width;
  along = distanceTo(stops[current], way);
  trip += 1;
  stand(along, way);
});
addEventListener("hashchange", openLinked);
document.documentElement.classList.add("has-map");
openLinked();
