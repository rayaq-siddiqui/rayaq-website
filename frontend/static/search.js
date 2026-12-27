(() => {
  const form = document.querySelector(".site-search");
  if (!form) return;
  const input = form.querySelector("input");

  const panel = document.createElement("ul");
  panel.className = "site-search-results";
  panel.hidden = true;
  const status = document.createElement("p");
  status.className = "visually-hidden";
  status.setAttribute("role", "status");
  form.append(panel, status);

  let timer;
  let latest = 0;

  const close = () => {
    latest += 1;
    clearTimeout(timer);
    panel.hidden = true;
  };

  const render = (results) => {
    panel.replaceChildren(
      ...results.map((result) => {
        const link = document.createElement("a");
        link.href = result.path;
        const title = document.createElement("strong");
        title.textContent = result.title;
        const section = document.createElement("span");
        section.textContent = result.section;
        link.append(title, section);
        const item = document.createElement("li");
        item.append(link);
        return item;
      })
    );
    panel.hidden = results.length === 0;
    status.textContent = results.length ? `${results.length} suggestions` : "No matches";
  };

  const update = async () => {
    const query = input.value.trim();
    const request = ++latest;
    if (!query) {
      panel.hidden = true;
      status.textContent = "";
      return;
    }
    try {
      const response = await fetch(`/search.json?q=${encodeURIComponent(query)}`);
      const { results } = await response.json();
      if (request === latest) render(results);
    } catch {
      if (request === latest) panel.hidden = true;
    }
  };

  input.addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(update, 120);
  });
  input.addEventListener("focus", () => {
    if (input.value.trim() && panel.childElementCount) panel.hidden = false;
  });

  form.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !panel.hidden) {
      event.preventDefault();
      close();
      input.focus();
      return;
    }
    if (panel.hidden || !["ArrowDown", "ArrowUp"].includes(event.key)) return;
    event.preventDefault();
    const stops = [input, ...panel.querySelectorAll("a")];
    const step = event.key === "ArrowDown" ? 1 : -1;
    stops[(stops.indexOf(document.activeElement) + step + stops.length) % stops.length].focus();
  });
  form.addEventListener("submit", close);
  form.addEventListener("focusout", (event) => {
    if (!form.contains(event.relatedTarget)) close();
  });

  document.addEventListener("keydown", (event) => {
    const typing = event.target.closest("input, textarea, select, [contenteditable]");
    if (event.key !== "/" || typing || event.ctrlKey || event.metaKey || event.altKey) return;
    event.preventDefault();
    input.focus();
  });
})();
