(() => {
  const HIT = 44;
  const TOGETHER = 22;
  const MAP_WIDTH = 1200;
  const MAP_HEIGHT = 517;

  const degrees = (value) => `${String(value).replace("-", "−")}°`;

  const clocks = new Map();
  function timeIn(zone) {
    if (!clocks.has(zone)) {
      clocks.set(zone, new Intl.DateTimeFormat("en-US", { timeZone: zone, hour: "numeric", minute: "2-digit" }));
    }
    return clocks.get(zone).format().replace(/\s/g, " ").toLowerCase();
  }

  function tick() {
    for (const clock of document.querySelectorAll("[data-zone]")) clock.textContent = timeIn(clock.dataset.zone);
  }
  tick();
  setInterval(tick, 10000);

  if (document.querySelector("[data-loading]")) {
    let busy = false;
    for (const type of ["pointerdown", "keydown", "wheel"]) addEventListener(type, () => (busy = true), { once: true });
    setTimeout(() => busy || document.querySelector(".wx-pin:not([hidden])") || location.reload(), 6000);
  }

  const chart = document.querySelector(".wx-chart");
  if (chart) setUpChart(chart);
  const map = document.querySelector(".wx-map");
  if (map) setUpMap(map);

  function setUpChart(chart) {
    const reader = chart.querySelector(".wx-reader");
    const rows = [...document.querySelectorAll(".wx-table tbody tr")];
    const read = (event) => {
      const box = chart.getBoundingClientRect();
      const part = Math.min(1, Math.max(0, (event.clientX - box.left) / box.width));
      const row = rows[Math.round(part * (rows.length - 1))];
      const [time, temperature, sky, rain] = [...row.cells].map((cell) => cell.textContent);
      reader.hidden = false;
      reader.style.setProperty("--at", `${row.dataset.x}%`);
      reader.querySelector("p").textContent = `${time} · ${temperature} · ${sky}${/^(–|0%)$/.test(rain) ? "" : ` · ${rain} rain`}`;
    };
    chart.addEventListener("pointerdown", read);
    chart.addEventListener("pointermove", read);
    for (const type of ["pointerleave", "pointercancel"]) {
      chart.addEventListener(type, () => (reader.hidden = true));
    }
  }

  function setUpMap(map) {
    const sea = map.querySelector(".wx-sea");
    const stage = map.querySelector(".wx-stage");
    const pin = map.querySelector(".wx-pin");
    const card = map.querySelector(".wx-card");
    const link = card.querySelector(".wx-card-link");
    const also = card.querySelector(".wx-also");
    const dock = map.querySelector(".wx-dock");
    const regions = document.querySelector(".wx-regions");
    const narrow = matchMedia("(max-width: 43.75em)");
    const part = (name) => card.querySelector(`[data-part="${name}"]`);

    const spots = [...map.querySelectorAll(".wx-spot")];
    const cities = JSON.parse(document.getElementById("wx-cities").textContent).map((city, i) => {
      spots[i].removeAttribute("title");
      return {
        ...city,
        spot: spots[i],
        x: Number(spots[i].style.getPropertyValue("--x")),
        y: Number(spots[i].style.getPropertyValue("--y")),
      };
    });
    const bySlug = new Map(cities.map((city) => [city.slug, city]));

    let view = { k: 1, tx: 0, ty: 0 };
    let box = [0, 0, MAP_WIDTH, MAP_HEIGHT];
    let active = null;
    let timer = 0;
    let press = null;

    const place = (city) => ({
      x: ((city.x * view.k + view.tx) / 100) * stage.clientWidth,
      y: ((city.y * view.k + view.ty) / 100) * stage.clientHeight + stage.offsetTop,
    });
    const inSea = ({ x, y }) => x >= 0 && y >= 0 && x <= sea.clientWidth && y <= sea.clientHeight;

    function near(x, y, distance) {
      return cities
        .map((city) => {
          const at = place(city);
          return { city, at, away: Math.hypot(at.x - x, at.y - y) };
        })
        .filter(({ at, away }) => away <= distance && inSea(at))
        .sort((a, b) => a.away - b.away)
        .map(({ city }) => city);
    }

    function raise(city) {
      active?.spot.classList.remove("is-active");
      active = city;
      city.spot.classList.add("is-active");
      pin.style.setProperty("--x", city.x);
      pin.style.setProperty("--y", city.y);
      const mark = pin.querySelector(".wx-mark");
      mark.dataset.band = city.band;
      mark.firstElementChild.setAttribute("href", `#wx-${city.band}`);
      pin.hidden = true;
      void pin.offsetWidth;
      pin.hidden = false;
      pin.dataset.side = "none";
      pin.style.setProperty("--drop", "0px");
    }

    function preview(city) {
      stop();
      const changed = active !== city || card.hidden;
      if (!changed) return;
      raise(city);
      link.href = city.spot.href;
      part("name").textContent = city.name;
      part("time").textContent = timeIn(city.timezone);
      const known = city.temp !== undefined;
      part("temp").textContent = known ? degrees(city.temp) : "–";
      card.querySelector(".wx-icon").toggleAttribute("hidden", !known);
      if (known) card.querySelector(".wx-icon use").setAttribute("href", `#wx-${city.icon}`);
      part("sky").textContent = known ? city.sky : "No reading right now";
      part("range").textContent = [
        city.high === undefined ? "" : `H ${degrees(city.high)} L ${degrees(city.low)}`,
        city.old ? `updated ${city.old}` : "",
      ].filter(Boolean).join(" · ");
      part("open").textContent = `Open ${city.name} →`;

      const at = place(city);
      const others = near(at.x, at.y, TOGETHER).filter((other) => other !== city).slice(0, 3);
      also.querySelectorAll("button").forEach((button) => button.remove());
      also.hidden = !others.length;
      for (const other of others) {
        const button = document.createElement("button");
        button.type = "button";
        button.tabIndex = -1;
        button.textContent = other.name;
        button.addEventListener("click", () => preview(other));
        also.append(button);
      }
      card.hidden = false;
      settle();
    }

    function settle() {
      const at = place(active);
      dock.style.visibility = narrow.matches ? "hidden" : "";
      if (narrow.matches) {
        card.style.left = card.style.top = "";
        pin.style.setProperty("--drop", `${Math.max(0, sea.clientHeight - at.y)}px`);
        return;
      }
      const flip = at.x + 30 + card.offsetWidth + 12 > sea.clientWidth;
      pin.dataset.side = flip ? "left" : "right";
      card.style.left = `${flip ? at.x - 30 - card.offsetWidth : at.x + 30}px`;
      card.style.top = `${Math.min(sea.clientHeight - card.offsetHeight - 12, Math.max(12, at.y - 28 - 56))}px`;
    }

    function clear() {
      stop();
      active?.spot.classList.remove("is-active");
      active = null;
      pin.hidden = true;
      card.hidden = true;
      dock.style.visibility = "";
    }

    function stop() {
      clearTimeout(timer);
      timer = 0;
    }

    function soon(action) {
      stop();
      timer = setTimeout(action, 100);
    }

    const pick = (event) => {
      const area = sea.getBoundingClientRect();
      return near(event.clientX - area.left, event.clientY - area.top, HIT)[0];
    };

    sea.addEventListener("pointermove", (event) => {
      if (event.pointerType === "touch") return;
      const city = pick(event);
      if (city && city === active && !card.hidden) stop();
      else if (city && card.hidden) preview(city);
      else if (city) soon(() => preview(city));
      else if (!card.hidden && !narrow.matches) soon(clear);
    });
    sea.addEventListener("pointerleave", (event) => {
      if (event.pointerType !== "touch" && !narrow.matches) soon(clear);
    });
    card.addEventListener("pointerenter", stop);
    card.addEventListener("pointerleave", (event) => {
      if (event.pointerType !== "touch" && !narrow.matches) soon(clear);
    });
    addEventListener("pointerdown", (event) => (press = event), { capture: true });
    sea.addEventListener("click", (event) => {
      if (press?.pointerType !== "touch") return;
      event.preventDefault();
      // Browsers can move a tap's click onto a nearby link, which may be the wrong city.
      const city = pick(press);
      if (city) preview(city);
      else clear();
    });
    addEventListener("keydown", (event) => {
      if (event.key === "Escape" && active) clear();
    });

    function fit() {
      const [x, y, width, height] = box;
      const world = width === MAP_WIDTH;
      const unit = stage.clientWidth / MAP_WIDTH;
      const k = world ? 1 : Math.min(sea.clientWidth / (width * unit), sea.clientHeight / (height * unit));
      view = {
        k,
        tx: world ? 0 : 50 - (k * (x + width / 2) * 100) / MAP_WIDTH,
        ty: world ? 0 : 50 - (k * (y + height / 2) * 100) / MAP_HEIGHT,
      };
      for (const [name, value] of Object.entries(view)) stage.style.setProperty(`--${name}`, value.toFixed(3));
      map.classList.toggle("is-zoomed", !world);
    }

    regions.hidden = false;
    regions.addEventListener("click", (event) => {
      const button = event.target.closest("button");
      if (!button) return;
      for (const other of regions.children) other.setAttribute("aria-pressed", String(other === button));
      box = button.dataset.box.split(" ").map(Number);
      clear();
      fit();
    });

    let width = 0;
    new ResizeObserver(() => {
      if (sea.clientWidth === width) return;
      width = sea.clientWidth;
      fit();
      clear();
    }).observe(sea);

    const rows = [...document.querySelectorAll(".wx-list a")];
    const list = document.querySelector(".wx-list");
    const point = (event) => {
      const row = event.target.closest("a[data-slug]");
      if (row) preview(bySlug.get(row.dataset.slug));
    };
    list.addEventListener("pointerover", (event) => event.pointerType === "touch" || point(event));
    list.addEventListener("focusin", point);
    list.addEventListener("pointerleave", clear);
    list.addEventListener("focusout", clear);

    const form = document.querySelector(".wx-search");
    const input = form.querySelector("input");
    const none = document.querySelector(".wx-none");
    const plain = (text) =>
      text.toLowerCase().replace(/ı/g, "i").normalize("NFKD").replace(/\p{M}/gu, "").replace(/[^\p{L}\p{N}]+/gu, " ").trim();

    function filter() {
      const words = plain(input.value).split(" ").filter(Boolean);
      let found = 0;
      for (const row of rows) {
        const terms = row.dataset.search.split(" ");
        const match = words.every((word) => terms.some((term) => term.startsWith(word)));
        row.parentElement.hidden = !match;
        bySlug.get(row.dataset.slug).spot.classList.toggle("is-dim", !match);
        found += match;
      }
      for (const section of list.children) section.hidden = !section.querySelector("li:not([hidden])");
      none.textContent = found ? "" : `No city matches “${input.value.trim()}”.`;
    }
    input.addEventListener("input", filter);
    if (input.value) filter();
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const first = input.value.trim() && rows.find((row) => !row.parentElement.hidden);
      if (first) location.href = first.href;
    });
  }
})();
