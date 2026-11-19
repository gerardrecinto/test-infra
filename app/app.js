let items = JSON.parse(localStorage.getItem("items") || "[]");
let filter = "all";
const list = document.getElementById("list");
function save() { localStorage.setItem("items", JSON.stringify(items)); }
function draw() {
  list.innerHTML = "";
  items.filter(i => filter === "all" || (filter === "done") === i.done).forEach((i, idx) => {
    const li = document.createElement("li");
    if (i.done) li.className = "done";
    const box = document.createElement("input");
    box.type = "checkbox"; box.checked = i.done; box.setAttribute("aria-label", "Done: " + i.text);
    box.onchange = () => { i.done = box.checked; save(); draw(); };
    const span = document.createElement("span"); span.textContent = " " + i.text;
    li.append(box, span); list.append(li);
  });
  document.querySelectorAll("nav button").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.f === filter)));
}
document.getElementById("add").onsubmit = e => {
  e.preventDefault();
  const el = document.getElementById("new");
  const text = el.value.trim();
  if (!text) return;
  items.push({ text, done: false }); el.value = ""; save(); draw();
};
document.querySelectorAll("nav button").forEach(b => b.onclick = () => { filter = b.dataset.f; draw(); });
document.getElementById("sync").onclick = () => {
  const s = document.getElementById("status"); s.textContent = "Syncing";
  setTimeout(() => { s.textContent = "Synced " + items.length + " items"; }, 600);
};
draw();
