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
  let roaming = false;
  let flight;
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

  // A tap leaves :hover on until the next one, so only a real pointer can hold Chip still.
  const held = matchMedia("(hover: hover)").matches ? ":hover, :focus-visible" : ":focus-visible";
  const busy = () => document.hidden || still.matches || bubble.textContent || button.matches(held);

  const walk = () => {
    if (busy()) return;
    if (roaming) return play("is-hopping");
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

  const leap = (land) => {
    const focused = document.activeElement === button;
    const from = chip.getBoundingClientRect();
    stop();
    flight?.cancel();
    bubble.textContent = "";
    land();
    if (focused) button.focus({ preventScroll: true });
    if (still.matches) return;
    const to = chip.getBoundingClientRect();
    const top = Math.min(innerHeight, Math.max(-from.height, from.top));
    chip.classList.toggle("faces-left", from.left > to.left);
    flight = chip.animate([{ transform: `translate(${from.left - to.left}px, ${top - to.top}px)` }, { transform: "none" }], { duration: 700, easing: "ease-in-out" });
    play("is-leaping");
    live();
  };

  const follow = () => {
    if (!roaming && visible.has(ledge)) return;
    const next = ledges.find((other) => visible.has(other));
    if (next) {
      leap(() => {
        roaming = false;
        ledge = next;
        chip.classList.remove("is-roaming");
        ledge.append(chip);
        place(room() * Math.random() * 0.5);
      });
    } else if (!roaming) {
      leap(() => {
        roaming = true;
        chip.classList.add("is-roaming");
        document.body.append(chip);
      });
    }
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
  chip.addEventListener("transitionend", (event) => {
    if (event.target === chip) chip.classList.remove("is-walking");
  });
  chip.addEventListener("animationend", (event) => {
    if (event.animationName === "chip-hop") chip.classList.remove("is-hopping");
    if (event.animationName === "chip-leap") chip.classList.remove("is-leaping");
  });

  const watch = new IntersectionObserver((entries) => {
    for (const { target, isIntersecting } of entries) visible[isIntersecting ? "add" : "delete"](target);
    follow();
  }, { rootMargin: "-84px 0px 0px", threshold: 0.9 });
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

  // A leap is drawn in pixels from where it began, so a narrower window would leave it off the edge.
  let width = innerWidth;
  addEventListener("resize", () => {
    if (innerWidth !== width) flight?.finish();
    width = innerWidth;
  });

  button.disabled = false;
  live();
})();
