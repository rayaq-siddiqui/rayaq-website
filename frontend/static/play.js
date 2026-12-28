(() => {
  if (!("IntersectionObserver" in window)) return;

  const observer = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      observer.unobserve(entry.target);
      entry.target.classList.add("playing");
    }
  }, { threshold: 0.6 });

  for (const scene of document.querySelectorAll("[data-play]")) {
    scene.addEventListener("animationend", (event) => {
      if (event.animationName === scene.dataset.play) scene.classList.remove("playing");
    });
    (scene.closest("a") || scene).addEventListener("pointerenter", () => scene.classList.add("playing"));
    observer.observe(scene);
  }
})();
