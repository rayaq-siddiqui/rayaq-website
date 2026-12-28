(() => {
  const race = document.querySelector("[data-race]");
  if (!race || !("IntersectionObserver" in window)) return;

  const go = () => race.classList.add("race-go");

  race.addEventListener("animationend", (event) => {
    if (event.animationName === "race") race.classList.remove("race-go");
  });
  (race.closest("a") || race).addEventListener("pointerenter", go);

  new IntersectionObserver((entries, observer) => {
    if (!entries.some((entry) => entry.isIntersecting)) return;
    observer.disconnect();
    go();
  }, { threshold: 0.6 }).observe(race);
})();
