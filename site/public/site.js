// The tape on the left measures this page: a number every 100 pixels and a red mark where each part starts.
const tape = document.querySelector(".tape");
const measure = () => {
  if (!tape || getComputedStyle(tape).display === "none") return;
  const height = document.body.offsetHeight, out = document.createDocumentFragment();
  for (let y = 100; y < height; y += 100) {
    const n = document.createElement("span");
    n.textContent = y; n.style.top = y + "px"; out.append(n);
  }
  for (const part of document.querySelectorAll("main > *, body > footer")) {
    const m = document.createElement("i");
    m.style.top = Math.round(part.getBoundingClientRect().top + scrollY) + "px"; out.append(m);
  }
  tape.replaceChildren(out);
};
measure();
document.fonts?.ready.then(measure);
new ResizeObserver(measure).observe(document.body);

const slider = document.querySelector(".stage input");
if (slider) {
  const move = () => slider.parentElement.style.setProperty("--cut", slider.value + "%");
  slider.addEventListener("input", move); move();
  // the old page keeps its full size while its window gets smaller
  const size = () => slider.parentElement.style.setProperty("--full", slider.parentElement.clientWidth + "px");
  new ResizeObserver(size).observe(slider.parentElement);
}

for (const b of document.querySelectorAll(".copy")) {
  b.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(b.dataset.text); b.textContent = "Copied"; }
    catch { b.textContent = "Select it"; }
    setTimeout(() => { b.textContent = "Copy"; }, 1800);
  });
}
