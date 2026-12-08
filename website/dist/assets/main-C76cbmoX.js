(function(){const t=document.createElement("link").relList;if(t&&t.supports&&t.supports("modulepreload"))return;for(const s of document.querySelectorAll('link[rel="modulepreload"]'))n(s);new MutationObserver(s=>{for(const o of s)if(o.type==="childList")for(const i of o.addedNodes)i.tagName==="LINK"&&i.rel==="modulepreload"&&n(i)}).observe(document,{childList:!0,subtree:!0});function r(s){const o={};return s.integrity&&(o.integrity=s.integrity),s.referrerPolicy&&(o.referrerPolicy=s.referrerPolicy),s.crossOrigin==="use-credentials"?o.credentials="include":s.crossOrigin==="anonymous"?o.credentials="omit":o.credentials="same-origin",o}function n(s){if(s.ep)return;s.ep=!0;const o=r(s);fetch(s.href,o)}})();async function k(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const t=await e.json();if(t.schema!==1||!Array.isArray(t.claims))throw new Error("unexpected data shape");return t}function M(e,t){try{const r=localStorage.getItem(e);if(!r)return t;const n=JSON.parse(r);return typeof n=="object"&&n!==null?{...t,...n}:t}catch{return t}}function x(e,t){try{localStorage.setItem(e,JSON.stringify(t))}catch{}}const L=window.matchMedia("(prefers-reduced-motion: reduce)");class C{constructor(t,r,n,s){this.steps=t,this.intervalMs=r,this.onStep=n,this.onState=s,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(L.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(t){this.step=Math.max(0,Math.min(t,this.steps-1)),this.onStep(this.step)}stop(t){window.clearInterval(this.timer),this.timer=void 0,this.onState(t)}}function E(e,t,r,n){const s={schema:1,package_version:r.package_version,data_sha256:r.data_sha256,claim_ids:n,exported_at:new Date().toISOString(),...t},o=new Blob([JSON.stringify(s,null,1)],{type:"application/json"}),i=document.createElement("a");i.href=URL.createObjectURL(o),i.download=e,i.click(),URL.revokeObjectURL(i.href)}const m=document.querySelector("#status"),$=document.querySelector("#error"),c=document.querySelector("#app"),_="study-015-bench",l=e=>e.replace(/[&<>"]/g,t=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[t]);function p(e,t){const r=e.claims.find(n=>n.id===t);if(!r)throw new Error(`claim ${t} missing`);return`<p class="claim"><span class="cid">${t}</span> ${l(r.text)}</p>`}const q=e=>Math.max(0,Math.min(100,(parseFloat(e)+2)/2*100));function y(e){const t=(r,n,s,o)=>`
    <li class="ledger-row ${n}">
      <span class="ledger-label">${r}</span>
      <span class="track" aria-hidden="true"><span class="dot" style="left:${q(s)}%"></span></span>
      <span class="ledger-value">mean div(F) <span class="num">${l(s)}</span>; ${o?"all 7 rollouts ended within 5 units of the goal":"not all 7 rollouts ended within 5 units of the goal"}</span>
    </li>`;return`<ul class="ledger" aria-label="Goal ledger for ${l(e.shape)}">
    ${t("Released code term","code",e.div_code,e.all_within_5_code)}
    ${t("Paper term","paper",e.div_paper,e.all_within_5_paper)}
  </ul>
  <p class="scale-note" aria-hidden="true"><span>minus 2, contracting</span><span>0, area kept</span></p>`}function v(e){return`<dl class="pair-list">
    <dt>SEA, released code term</dt><dd class="num">${l(e.sea_code)}</dd>
    <dt>SEA, paper term</dt><dd class="num accent">${l(e.sea_paper)}</dd>
    <dt>Log ratio of SEA, paper over code</dt><dd class="num">${l(e.d_sea)}</dd>
    <dt>Mean div(F), released code term</dt><dd class="num">${l(e.div_code)}</dd>
    <dt>Mean div(F), paper term</dt><dd class="num accent">${l(e.div_paper)}</dd>
  </dl>`}function T(e,t){const r=Math.log(50),n=Math.log(1e3),s=i=>(Math.log(i)-r)/(n-r)*100;return`<ul class="bars">${e.map(i=>{const u=s(i.sea_code_raw),h=s(i.sea_paper_raw);return`<li class="bar-row${i.shape===t?" is-selected":""}">
      <span class="bar-name mono">${l(i.shape)}</span>
      <span class="bar-track" aria-hidden="true">
        <span class="link" style="left:${Math.min(u,h)}%;width:${Math.abs(h-u)}%"></span>
        <span class="mark code" style="left:${u}%"></span>
        <span class="mark paper" style="left:${h}%"></span>
      </span>
      <span class="bar-values num">${l(i.sea_code)} to ${l(i.sea_paper)}</span>
    </li>`}).join("")}</ul>
    <p class="axis-note">Log axis from 50 to 1000 SEA units. Grey ring: released code term. Filled green dot: paper term. Lower SEA is closer to the demonstration.</p>`}function P(e){const t=e.shapes,r=t.map(a=>a.shape),n=M(_,{shape:"leaf2",compare:"leaf1"}),s={shape:r.includes(n.shape)?n.shape:"leaf2",compare:r.includes(n.compare)?n.compare:"leaf1"},o=t.find(a=>a.shape==="leaf2");c.innerHTML=`
  <header class="sheet-head">
    <p class="kicker">KoopMotion, arXiv 2509.09074v2, on LASA handwriting shapes</p>
    <h1>The divergence term KoopMotion writes, against the one its code trains with</h1>
  </header>
  <section class="first" aria-label="Question and finding">
    <div class="first-text">
      <p class="question">The paper penalises the divergence of the displacement field F(x) = f(x) minus x at each point. The released code penalises the squared mean of div f. Does training with the paper's term change how closely rollouts follow the demonstrations?</p>
      <h2>Paper term against released code term, 12 shapes, seed 0</h2>
      ${p(e,"C1")}
      ${p(e,"C3")}
      ${p(e,"C2")}
      <h3>Control: the released code term, same shapes, seed, data and config</h3>
      ${p(e,"C5")}
      <p><a class="action" href="#bench">Open the shape bench</a></p>
    </div>
    <aside class="first-case card" aria-labelledby="case-h">
      <h2 id="case-h">Saved shape leaf2, seed 0, both terms</h2>
      ${y(o)}
      ${v(o)}
    </aside>
  </section>

  <section class="half" aria-labelledby="paper-h">
    <h2 id="paper-h">The paper</h2>
    <p>KoopMotion learns a flow field from handwritten LASA demonstrations so that a robot started anywhere is carried along the stroke to its end point. The field is built from a Koopman operator fitted to the demonstrations, plus a divergence term that the paper describes as keeping the field almost divergence free.</p>
    <p>In plain terms: fit a field to the strokes, roll it out from the start points, and score each rollout by how far it strays from the demonstration (SEA, swept error area) and how well its timing lines up (DTWD, dynamic time warping distance).</p>
    <h3>Reproduction on Bended Line, released code term, 3 seeds</h3>
    ${p(e,"C9")}
  </section>

  <section class="half" aria-labelledby="ours-h">
    <h2 id="ours-h">Our work</h2>
    <p>We trained every cohort shape twice, once with the code's term and once with the term as the paper writes it, everything else fixed, and sealed the protocol before the cohort ran.</p>
    <h3>Mechanism check, 12 shapes, seed 0</h3>
    ${p(e,"C4")}
    <h3>Secondary measure, DTWD, 12 shapes, seed 0</h3>
    ${p(e,"C6")}
    <h3>Checks on the 24 cohort runs</h3>
    ${p(e,"C11")}
    ${p(e,"C7")}
    ${p(e,"C8")}
    <h3>How to read this</h3>
    ${p(e,"C10")}
  </section>

  <section id="bench" class="bench" aria-labelledby="bench-h" tabindex="-1">
    <h2 id="bench-h">Shape bench: 12 LASA shapes, seed 0, both terms</h2>
    <p class="muted">Pick a shape to see its saved values, pick a second shape to compare, then export the pair. Values are from claims C12 and C13.</p>
    <div class="bench-grid">
      <div class="shape-list" role="group" aria-label="Shapes">
        ${r.map(a=>`<button type="button" class="shape-btn mono" data-shape="${l(a)}" aria-pressed="false">${l(a)}</button>`).join("")}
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
            <select id="compare">${r.map(a=>`<option value="${l(a)}">${l(a)}</option>`).join("")}</select>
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
      <ul class="claim-list">${e.claims.map(a=>`<li><span class="cid">${a.id}</span> ${l(a.text)}</li>`).join("")}</ul>
      <p class="muted">Data file sha256 <span class="mono hash">${l(e.data_sha256)}</span>, package version <span class="mono">${l(e.package_version)}</span>. The export checker is website/tools/check_export.py.</p>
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
  </section>`;const i=a=>t.find(d=>d.shape===a),u=c.querySelector("#compare"),h=()=>{const a=i(s.shape),d=i(s.compare);c.querySelector("#sel-name").textContent=a.shape,c.querySelector("#sel-ledger").innerHTML=y(a),c.querySelector("#sel-evidence").innerHTML=v(a),c.querySelector("#cmp-ledger").innerHTML=y(d),c.querySelector("#cmp-evidence").innerHTML=v(d),c.querySelector("#chart").innerHTML=T(t,a.shape),u.value=d.shape,c.querySelectorAll(".shape-btn").forEach(S=>S.setAttribute("aria-pressed",String(S.dataset.shape===a.shape))),x(_,s)};c.querySelectorAll(".shape-btn").forEach(a=>a.addEventListener("click",()=>{s.shape=a.dataset.shape,h()})),u.addEventListener("change",()=>{s.compare=u.value,h()});const b=c.querySelector("#play"),g=c.querySelector("#pause"),w=c.querySelector("#playstate"),f=new C(r.length,1200,a=>{s.shape=r[a],h()},a=>{w.textContent=a});L.matches&&(b.hidden=!0,g.hidden=!0,w.hidden=!0,c.querySelector("#rm-note").hidden=!1),b.addEventListener("click",()=>{f.jump(Math.max(0,r.indexOf(s.shape))),f.play()}),g.addEventListener("click",()=>f.pause()),c.querySelector("#export").addEventListener("click",()=>{const a=d=>({shape:d.shape,sea_code:d.sea_code,sea_paper:d.sea_paper,d_sea:d.d_sea,div_code:d.div_code,div_paper:d.div_paper,all_within_5_code:d.all_within_5_code,all_within_5_paper:d.all_within_5_paper});E(`study-015-${s.shape}-vs-${s.compare}.json`,{selected:a(i(s.shape)),compared:a(i(s.compare))},e,["C12","C13","C5"])}),h()}async function A(){m.setAttribute("aria-busy","true"),m.textContent="Loading saved results",$.hidden=!0,c.hidden=!0;try{const e=await k();if(!Array.isArray(e.shapes)||e.shapes.length===0)throw new Error("no shapes");P(e),c.hidden=!1,c.setAttribute("data-ready",""),m.setAttribute("aria-busy","false"),m.textContent="Saved results loaded"}catch{m.setAttribute("aria-busy","false"),m.textContent="",$.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{A()});A();
