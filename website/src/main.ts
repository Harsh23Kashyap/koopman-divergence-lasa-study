import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Shape {
  shape: string; sea_code: string; sea_paper: string; d_sea: string; div_code: string; div_paper: string;
  sea_code_raw: number; sea_paper_raw: number; all_within_5_code: boolean; all_within_5_paper: boolean;
}

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const PREFS = "study-015-bench";

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);

function claim(data: StudyData, id: string): string {
  const c = data.claims.find((x) => x.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return `<p class="claim"><span class="cid">${id}</span> ${esc(c.text)}</p>`;
}

// div(F) on a fixed scale from minus 2 (left) to 0 (right).
const divPos = (v: string) => Math.max(0, Math.min(100, ((parseFloat(v) + 2) / 2) * 100));

function ledger(s: Shape): string {
  const row = (label: string, cls: string, div: string, reached: boolean) => `
    <li class="ledger-row ${cls}">
      <span class="ledger-label">${label}</span>
      <span class="track" aria-hidden="true"><span class="dot" style="left:${divPos(div)}%"></span></span>
      <span class="ledger-value">mean div(F) <span class="num">${esc(div)}</span>; ${reached ? "all 7 rollouts ended within 5 units of the goal" : "not all 7 rollouts ended within 5 units of the goal"}</span>
    </li>`;
  return `<ul class="ledger" aria-label="Goal ledger for ${esc(s.shape)}">
    ${row("Released code term", "code", s.div_code, s.all_within_5_code)}
    ${row("Paper term", "paper", s.div_paper, s.all_within_5_paper)}
  </ul>
  <p class="scale-note" aria-hidden="true"><span>minus 2, contracting</span><span>0, area kept</span></p>`;
}

function evidence(s: Shape): string {
  return `<dl class="pair-list">
    <dt>SEA, released code term</dt><dd class="num">${esc(s.sea_code)}</dd>
    <dt>SEA, paper term</dt><dd class="num accent">${esc(s.sea_paper)}</dd>
    <dt>Log ratio of SEA, paper over code</dt><dd class="num">${esc(s.d_sea)}</dd>
    <dt>Mean div(F), released code term</dt><dd class="num">${esc(s.div_code)}</dd>
    <dt>Mean div(F), paper term</dt><dd class="num accent">${esc(s.div_paper)}</dd>
  </dl>`;
}

function chart(shapes: Shape[], selected: string): string {
  const lo = Math.log(50), hi = Math.log(1000);
  const x = (v: number) => ((Math.log(v) - lo) / (hi - lo)) * 100;
  const rows = shapes.map((s) => {
    const a = x(s.sea_code_raw), b = x(s.sea_paper_raw);
    return `<li class="bar-row${s.shape === selected ? " is-selected" : ""}">
      <span class="bar-name mono">${esc(s.shape)}</span>
      <span class="bar-track" aria-hidden="true">
        <span class="link" style="left:${Math.min(a, b)}%;width:${Math.abs(b - a)}%"></span>
        <span class="mark code" style="left:${a}%"></span>
        <span class="mark paper" style="left:${b}%"></span>
      </span>
      <span class="bar-values num">${esc(s.sea_code)} to ${esc(s.sea_paper)}</span>
    </li>`;
  }).join("");
  return `<ul class="bars">${rows}</ul>
    <p class="axis-note">Log axis from 50 to 1000 SEA units. Grey ring: released code term. Filled green dot: paper term. Lower SEA is closer to the demonstration.</p>`;
}

function render(data: StudyData): void {
  const shapes = data.shapes as Shape[];
  const names = shapes.map((s) => s.shape);
  const saved = readPrefs(PREFS, { shape: "leaf2", compare: "leaf1" });
  const state = { shape: names.includes(saved.shape) ? saved.shape : "leaf2", compare: names.includes(saved.compare) ? saved.compare : "leaf1" };
  const leaf2 = shapes.find((s) => s.shape === "leaf2")!;

  app.innerHTML = `
  <header class="sheet-head">
    <p class="kicker">KoopMotion, arXiv 2509.09074v2, on LASA handwriting shapes</p>
    <h1>The divergence term KoopMotion writes, against the one its code trains with</h1>
  </header>
  <section class="first" aria-label="Question and finding">
    <div class="first-text">
      <p class="question">The paper penalises the divergence of the displacement field F(x) = f(x) minus x at each point. The released code penalises the squared mean of div f. Does training with the paper's term change how closely rollouts follow the demonstrations?</p>
      <h2>Paper term against released code term, 12 shapes, seed 0</h2>
      ${claim(data, "C1")}
      ${claim(data, "C3")}
      ${claim(data, "C2")}
      <h3>Control: the released code term, same shapes, seed, data and config</h3>
      ${claim(data, "C5")}
      <p><a class="action" href="#bench">Open the shape bench</a></p>
    </div>
    <aside class="first-case card" aria-labelledby="case-h">
      <h2 id="case-h">Saved shape leaf2, seed 0, both terms</h2>
      ${ledger(leaf2)}
      ${evidence(leaf2)}
    </aside>
  </section>

  <section class="half" aria-labelledby="paper-h">
    <h2 id="paper-h">The paper</h2>
    <p>KoopMotion learns a flow field from handwritten LASA demonstrations so that a robot started anywhere is carried along the stroke to its end point. The field is built from a Koopman operator fitted to the demonstrations, plus a divergence term that the paper describes as keeping the field almost divergence free.</p>
    <p>In plain terms: fit a field to the strokes, roll it out from the start points, and score each rollout by how far it strays from the demonstration (SEA, swept error area) and how well its timing lines up (DTWD, dynamic time warping distance).</p>
    <h3>Reproduction on Bended Line, released code term, 3 seeds</h3>
    ${claim(data, "C9")}
  </section>

  <section class="half" aria-labelledby="ours-h">
    <h2 id="ours-h">Our work</h2>
    <p>We trained every cohort shape twice, once with the code's term and once with the term as the paper writes it, everything else fixed, and sealed the protocol before the cohort ran.</p>
    <h3>Mechanism check, 12 shapes, seed 0</h3>
    ${claim(data, "C4")}
    <h3>Secondary measure, DTWD, 12 shapes, seed 0</h3>
    ${claim(data, "C6")}
    <h3>Checks on the 24 cohort runs</h3>
    ${claim(data, "C11")}
    ${claim(data, "C7")}
    ${claim(data, "C8")}
    <h3>How to read this</h3>
    ${claim(data, "C10")}
  </section>

  <section id="bench" class="bench" aria-labelledby="bench-h" tabindex="-1">
    <h2 id="bench-h">Shape bench: 12 LASA shapes, seed 0, both terms</h2>
    <p class="muted">Pick a shape to see its saved values, pick a second shape to compare, then export the pair. Values are from claims C12 and C13.</p>
    <div class="bench-grid">
      <div class="shape-list" role="group" aria-label="Shapes">
        ${names.map((n) => `<button type="button" class="shape-btn mono" data-shape="${esc(n)}" aria-pressed="false">${esc(n)}</button>`).join("")}
      </div>
      <div class="bench-main">
        <div class="stack-grid">
          <article class="card" aria-live="polite">
            <h3 id="sel-h">Selected: <span class="mono" id="sel-name"></span></h3>
            <div id="sel-ledger"></div>
            <div id="sel-evidence"></div>
          </article>
          <article class="card">
            <h3><label for="compare">Compare with</label></h3>
            <select id="compare">${names.map((n) => `<option value="${esc(n)}">${esc(n)}</option>`).join("")}</select>
            <div id="cmp-ledger"></div>
            <div id="cmp-evidence"></div>
          </article>
        </div>
        <div class="controls">
          <button type="button" id="play">Walk through the shapes</button>
          <button type="button" id="pause">Pause</button>
          <span id="playstate" class="muted" role="status">paused</span>
          <span id="rm-note" class="muted" hidden>Reduced motion is on, so the walk-through is off; use the shape list.</span>
          <button type="button" id="export" class="primary">Export this pair as JSON</button>
        </div>
        <h3>SEA per shape, released code term and paper term, seed 0</h3>
        <div id="chart"></div>
      </div>
    </div>
  </section>

  <section class="disclosures" aria-label="Methods, evidence and sources">
    <details>
      <summary>Methods and limits</summary>
      <p>Each cohort run trains one shape with one term at seed 0 using the shipped config, then rolls out from the 7 demonstration start points. SEA and DTWD are our own implementations, because the repository ships no metric code. The cohort is 12 of the LASA shapes; the development shape Bended Line is left out. One seed per shape is why the spread rule returns inconclusive. The paper's term ran at the code's weight without tuning, and the paper's baselines were not rerun.</p>
    </details>
    <details>
      <summary>Evidence: every claim on this page</summary>
      <ul class="claim-list">${data.claims.map((c) => `<li><span class="cid">${c.id}</span> ${esc(c.text)}</li>`).join("")}</ul>
      <p class="muted">Data file sha256 <span class="mono hash">${esc(data.data_sha256)}</span>, package version <span class="mono">${esc(data.package_version)}</span>. The export checker is website/tools/check_export.py.</p>
    </details>
    <details>
      <summary>Sources and licenses</summary>
      <ul>
        <li>Paper: arXiv 2509.09074v2, by Alice Kate Li, Thales C. Silva, Victoria Edwards, Vijay Kumar and M. Ani Hsieh, GRASP Laboratory, University of Pennsylvania.</li>
        <li>Code: github.com/alicekl/koopmotion, MIT license.</li>
        <li>Data: LASA handwriting dataset through pyLasaDataset, which declares Public Domain.</li>
        <li>Design review used the Unslop signs list by Damir Sokolovsky, CC BY 4.0.</li>
      </ul>
    </details>
  </section>`;

  const byName = (n: string) => shapes.find((s) => s.shape === n)!;
  const compareSel = app.querySelector<HTMLSelectElement>("#compare")!;
  const show = (): void => {
    const s = byName(state.shape), c = byName(state.compare);
    app.querySelector("#sel-name")!.textContent = s.shape;
    app.querySelector("#sel-ledger")!.innerHTML = ledger(s);
    app.querySelector("#sel-evidence")!.innerHTML = evidence(s);
    app.querySelector("#cmp-ledger")!.innerHTML = ledger(c);
    app.querySelector("#cmp-evidence")!.innerHTML = evidence(c);
    app.querySelector("#chart")!.innerHTML = chart(shapes, s.shape);
    compareSel.value = c.shape;
    app.querySelectorAll<HTMLButtonElement>(".shape-btn").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.shape === s.shape)));
    writePrefs(PREFS, state);
  };

  app.querySelectorAll<HTMLButtonElement>(".shape-btn").forEach((b) => b.addEventListener("click", () => { state.shape = b.dataset.shape!; show(); }));
  compareSel.addEventListener("change", () => { state.compare = compareSel.value; show(); });

  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = app.querySelector<HTMLButtonElement>("#pause")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;
  const playback = new Playback(names.length, 1200, (i) => { state.shape = names[i]; show(); }, (s) => { playState.textContent = s; });
  if (reducedMotion.matches) {
    playBtn.hidden = true; pauseBtn.hidden = true; playState.hidden = true;
    app.querySelector<HTMLElement>("#rm-note")!.hidden = false;
  }
  playBtn.addEventListener("click", () => { playback.jump(Math.max(0, names.indexOf(state.shape))); playback.play(); });
  pauseBtn.addEventListener("click", () => playback.pause());

  app.querySelector("#export")!.addEventListener("click", () => {
    const pick = (s: Shape) => ({ shape: s.shape, sea_code: s.sea_code, sea_paper: s.sea_paper, d_sea: s.d_sea, div_code: s.div_code, div_paper: s.div_paper,
      all_within_5_code: s.all_within_5_code, all_within_5_paper: s.all_within_5_paper });
    downloadJson(`study-015-${state.shape}-vs-${state.compare}.json`, { selected: pick(byName(state.shape)), compared: pick(byName(state.compare)) }, data, ["C12", "C13", "C5"]);
  });
  show();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  app.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.shapes) || data.shapes.length === 0) throw new Error("no shapes");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
