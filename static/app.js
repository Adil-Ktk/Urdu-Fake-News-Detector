// Sach ya Jhoot - page behaviour
document.documentElement.classList.add("js");

const form = document.getElementById("checkForm");
const box = document.getElementById("news");
const btn = document.getElementById("checkBtn");
const btnLabel = btn.querySelector(".label");
const verdict = document.getElementById("verdict");
const counter = document.getElementById("counter");
const examples = JSON.parse(document.getElementById("examples").textContent);
const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
const MIN_SCAN_MS = 700; // keep the scanning animation visible long enough to read

const wait = (ms) => new Promise((r) => setTimeout(r, ms));

// Live word counter: 50+ words gives the most reliable result
function updateCounter() {
  const n = box.value.trim() ? box.value.trim().split(/\s+/).length : 0;
  counter.textContent = `${n} word${n === 1 ? "" : "s"}${n && n < 50 ? " · 50+ works best" : ""}`;
  counter.classList.toggle("is-good", n >= 50);
}
// A verdict belongs to the text it was made from, so drop it as soon as the text changes
function resetVerdict() {
  if (!verdict.querySelector(".empty")) verdict.innerHTML = document.getElementById("emptyTpl").innerHTML;
}
function textChanged() { updateCounter(); resetVerdict(); }
box.addEventListener("input", textChanged);
updateCounter();

// Enter checks the news, Shift+Enter adds a new line
box.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey && !e.isComposing) {
    e.preventDefault();
    form.requestSubmit();
  }
});

function setScanning(on) {
  form.classList.toggle("is-scanning", on);
  form.querySelectorAll("button").forEach((b) => { b.disabled = on; });
  box.readOnly = on; // the text must not change while it is being checked
  btnLabel.textContent = on ? "Analyzing…" : "Check news";
  if (on) {
    verdict.innerHTML = `<div class="card loading"><div class="dots"><span></span><span></span><span></span></div>
      <p>Reading the article…</p></div>`;
  }
}

// Check without reloading the page: post the form, then take the verdict from the returned page
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  if (btn.disabled) return; // a check is already running
  if (!box.value.trim()) { box.focus(); return; }
  const started = performance.now();
  setScanning(true);
  try {
    const res = await fetch(form.action || "/", { method: "POST", body: new FormData(form) });
    if (!res.ok) throw new Error(res.status);
    const page = new DOMParser().parseFromString(await res.text(), "text/html");
    if (!reduceMotion) await wait(MIN_SCAN_MS - (performance.now() - started));
    verdict.innerHTML = page.getElementById("verdict").innerHTML;
    box.value = page.getElementById("news").value; // text may have been un-reversed by the server
    updateCounter();
    setScanning(false);
    showResult();
  } catch {
    setScanning(false);
    HTMLFormElement.prototype.submit.call(form); // fall back to a normal page load
  }
});

// Count the confidence number up, and bring the verdict into view on phones
function showResult() {
  const count = verdict.querySelector(".count");
  if (count && !reduceMotion) {
    const target = parseFloat(count.dataset.value);
    const t0 = performance.now() + 300;
    const tick = (now) => {
      const p = Math.min(Math.max((now - t0) / 1000, 0), 1);
      count.textContent = (target * (1 - Math.pow(1 - p, 3))).toFixed(1);
      if (p < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }
  if (innerWidth <= 900) verdict.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "start" });
}
if (verdict.dataset.hasResult) showResult(); // result rendered by a normal page load

// Example and clear buttons
document.querySelectorAll("[data-example]").forEach((b) =>
  b.addEventListener("click", () => {
    box.value = examples[b.dataset.example];
    textChanged();
    box.focus();
  })
);
document.getElementById("clearBtn").addEventListener("click", () => {
  box.value = "";
  textChanged();
  box.focus();
});

// Model comparison bars grow when scrolled into view
const bars = document.querySelector(".bars");
new IntersectionObserver((entries, obs) => {
  if (entries[0].isIntersecting) { bars.classList.add("in-view"); obs.disconnect(); }
}, { threshold: 0.3 }).observe(bars);
