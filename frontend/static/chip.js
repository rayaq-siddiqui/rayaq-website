(() => {
  const chip = document.querySelector(".chip");
  const button = chip.querySelector("button");
  const bubble = chip.querySelector(".chip-says");
  const ledges = [...document.querySelectorAll(".ledge")];
  const visible = new Set();
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const lines = ["Hi! I'm Chip.", "LGTM", "Works on my chip", "Nice chalk, huh?", "git push, git paid", "I live here now", "0.1 + 0.2 = 0.3, ish"];
  const speed = 70;
  let ledge = chip.parentElement;
  let line = 0;
  let x = 0;
  let stroll;
  let quiet;

  const room = () => Math.max(0, ledge.clientWidth - chip.offsetWidth);

  const place = (next, seconds = 0) => {
    x = next;
    chip.style.setProperty("--walk", `${seconds}s`);
    chip.style.setProperty("--x", `${x}px`);
  };

  const stop = () => {
    if (!chip.classList.contains("is-walking")) return;
    place(chip.getBoundingClientRect().left - ledge.getBoundingClientRect().left);
    chip.classList.remove("is-walking");
  };

  const busy = () => document.hidden || still.matches || !visible.has(ledge) || bubble.textContent || button.matches(":hover, :focus-visible");

  const walk = () => {
    if (busy()) return;
    const far = Math.min(room(), 160);
    if (far < 12) return;
    const step = far * (0.4 + Math.random() * 0.6);
    const right = x + step > room() ? false : x - step < 0 || Math.random() < 0.6;
    const next = Math.min(room(), Math.max(0, right ? x + step : x - step));
    chip.classList.toggle("faces-left", !right);
    chip.classList.add("is-walking");
    place(next, Math.abs(next - x) / speed);
  };

  const live = () => {
    clearTimeout(stroll);
    stroll = setTimeout(() => {
      walk();
      live();
    }, 3500 + Math.random() * 4500);
  };

  const play = (name) => {
    chip.classList.remove(name);
    void chip.offsetWidth;
    chip.classList.add(name);
  };

  const move = () => {
    if (visible.has(ledge) || chip.contains(document.activeElement)) return;
    const next = ledges.find((other) => visible.has(other));
    if (!next) return;
    stop();
    ledge = next;
    bubble.textContent = "";
    ledge.append(chip);
    chip.classList.remove("faces-left");
    place(room() * Math.random() * 0.5);
    play("is-arriving");
    live();
  };

  button.addEventListener("click", () => {
    stop();
    play("is-hopping");
    bubble.textContent = lines[line++ % lines.length];
    chip.classList.toggle("speaks-left", chip.getBoundingClientRect().left + bubble.offsetWidth > document.documentElement.clientWidth - 16);
    clearTimeout(quiet);
    quiet = setTimeout(() => (bubble.textContent = ""), 2600);
  });
  button.addEventListener("pointerenter", stop);
  button.addEventListener("focus", stop);
  button.addEventListener("blur", () => setTimeout(move));
  chip.addEventListener("transitionend", (event) => {
    if (event.target === chip) chip.classList.remove("is-walking");
  });
  chip.addEventListener("animationend", (event) => {
    if (event.animationName === "chip-hop") chip.classList.remove("is-hopping");
    if (event.animationName === "chip-arrive") chip.classList.remove("is-arriving");
  });

  const watch = new IntersectionObserver((entries) => {
    for (const { target, isIntersecting } of entries) visible[isIntersecting ? "add" : "delete"](target);
    move();
  }, { threshold: 0.9 });
  const measure = new ResizeObserver(() => {
    if (x > room()) {
      chip.classList.remove("is-walking");
      place(room());
    }
  });
  for (const each of ledges) {
    watch.observe(each);
    measure.observe(each);
  }

  button.disabled = false;
  live();
})();
