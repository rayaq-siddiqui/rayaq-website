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

  document.documentElement.classList.add("has-shortcuts");
  document.addEventListener("keydown", (event) => {
    if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey || event.repeat) return;
    if (event.target.closest("input, textarea, select, [contenteditable]")) return;
    if (document.querySelector(":popover-open")) return;
    document.querySelector(`.hero-links [data-key="${CSS.escape(event.key.toLowerCase())}"]:not([hidden])`)?.click();
  });
})();
