const toc = document.querySelector(".jj-toc");
const rail = matchMedia("(min-width: 85em)");

const nav = document.querySelector(".jj-nav");
const showCurrentPage = () => {
  const link = nav?.querySelector('a[aria-current="page"]');
  if (!link) return;
  const offset = link.getBoundingClientRect().top - nav.getBoundingClientRect().top;
  if (offset > nav.clientHeight * 0.8) nav.scrollTop += offset - nav.clientHeight / 2;
};
showCurrentPage();
nav?.addEventListener("toggle", showCurrentPage);

if (toc) {
  const syncToc = () => {
    toc.open = rail.matches;
  };
  syncToc();
  rail.addEventListener("change", syncToc);

  const links = new Map(
    [...toc.querySelectorAll("a")].map((link) => [decodeURIComponent(link.hash.slice(1)), link]),
  );
  const headings = [...links.keys()].map((id) => document.getElementById(id)).filter(Boolean);
  let current;

  const markCurrent = () => {
    const line = innerHeight * 0.25;
    const heading = headings.findLast((item) => item.getBoundingClientRect().top <= line);
    const link = heading && links.get(heading.id);
    if (link === current) return;
    current?.removeAttribute("aria-current");
    link?.setAttribute("aria-current", "true");
    current = link;
    if (link && rail.matches) {
      const box = toc.getBoundingClientRect();
      const row = link.getBoundingClientRect();
      if (row.top < box.top || row.bottom > box.bottom) toc.scrollTop += row.top - box.top - box.height / 2;
    }
  };

  let queued = false;
  addEventListener(
    "scroll",
    () => {
      if (queued) return;
      queued = true;
      requestAnimationFrame(() => {
        queued = false;
        markCurrent();
      });
    },
    { passive: true },
  );
  markCurrent();

  toc.addEventListener("click", (event) => {
    if (event.target.closest("a") && !rail.matches) toc.open = false;
  });
}

// role="img" hides a diagram's links from screen readers.
for (const link of document.querySelectorAll('svg[role="img"] a')) link.closest("svg").setAttribute("role", "group");

// Safari doesn't let the keyboard reach a box just because it scrolls.
for (const box of document.querySelectorAll(".jj-article pre, .jj-article > table, .jj-table-wrap, .jj-diagram")) {
  if (box.scrollWidth > box.clientWidth) box.tabIndex = 0;
}
