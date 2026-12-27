const form = document.querySelector("[data-editor]");
const title = form.elements.title;
const slug = form.elements.slug;
const unsaved = document.querySelector("[data-unsaved]");
let dirty = form.hasAttribute("data-dirty");
let slugFollowsTitle = !slug.value;

function slugify(text) {
  return text
    .normalize("NFKD")
    .replace(/[\u0300-\u036f'’]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
}

unsaved.hidden = !dirty;

form.addEventListener("input", (event) => {
  if (event.target === slug) slugFollowsTitle = !slug.value;
  if (event.target === title && slugFollowsTitle) slug.value = slugify(title.value);
  dirty = true;
  unsaved.hidden = false;
});

form.addEventListener("submit", () => {
  dirty = false;
});

window.addEventListener("beforeunload", (event) => {
  if (dirty) event.preventDefault();
});

document.addEventListener("keydown", (event) => {
  if (!(event.metaKey || event.ctrlKey) || event.key.toLowerCase() !== "s") return;
  event.preventDefault();
  form.requestSubmit(form.querySelector('[value="save"]'));
});
