const items = [...document.querySelectorAll(".timeline-item")];
const expand = document.querySelector("[data-expand]");
const print = document.querySelector("[data-print]");

function allOpen() {
  return items.every((item) => item.open);
}

function label() {
  expand.textContent = allOpen() ? "Collapse all" : "Expand all";
}

expand.addEventListener("click", () => {
  const open = !allOpen();
  items.forEach((item) => (item.open = open));
  label();
});
items.forEach((item) => item.addEventListener("toggle", label));
print.addEventListener("click", () => window.print());
expand.hidden = false;
print.hidden = false;
