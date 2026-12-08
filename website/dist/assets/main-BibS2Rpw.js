(function(){const t=document.createElement("link").relList;if(t&&t.supports&&t.supports("modulepreload"))return;for(const s of document.querySelectorAll('link[rel="modulepreload"]'))a(s);new MutationObserver(s=>{for(const i of s)if(i.type==="childList")for(const c of i.addedNodes)c.tagName==="LINK"&&c.rel==="modulepreload"&&a(c)}).observe(document,{childList:!0,subtree:!0});function r(s){const i={};return s.integrity&&(i.integrity=s.integrity),s.referrerPolicy&&(i.referrerPolicy=s.referrerPolicy),s.crossOrigin==="use-credentials"?i.credentials="include":s.crossOrigin==="anonymous"?i.credentials="omit":i.credentials="same-origin",i}function a(s){if(s.ep)return;s.ep=!0;const i=r(s);fetch(s.href,i)}})();async function B(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const t=await e.json();if(t.schema!==1||!Array.isArray(t.claims))throw new Error("unexpected data shape");return t}function F(e,t){try{const r=localStorage.getItem(e);if(!r)return t;const a=JSON.parse(r);return typeof a=="object"&&a!==null?{...t,...a}:t}catch{return t}}function M(e,t){try{localStorage.setItem(e,JSON.stringify(t))}catch{}}function R(e,t,r,a){const s={schema:1,package_version:r.package_version,data_sha256:r.data_sha256,claim_ids:a,exported_at:new Date().toISOString(),...t},i=new Blob([JSON.stringify(s,null,1)],{type:"application/json"}),c=document.createElement("a");c.href=URL.createObjectURL(i),c.download=e,c.click(),URL.revokeObjectURL(c.href)}const $=window.matchMedia("(prefers-reduced-motion: reduce)");class O{constructor(t,r,a,s){this.steps=t,this.intervalMs=r,this.onStep=a,this.onState=s,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if($.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(t){this.step=Math.max(0,Math.min(t,this.steps-1)),this.onStep(this.step)}stop(t){window.clearInterval(this.timer),this.timer=void 0,this.onState(t)}}const C="longsumm-faithfulness-viewer",m=document.querySelector("#status"),E=document.querySelector("#error"),d=document.querySelector("#app"),h=e=>e.replace(/[&<>"]/g,t=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[t]);function l(e,t){const r=e.claims.find(a=>a.id===t);if(!r)throw new Error(`missing claim ${t}`);return h(r.text)}function j(e){return e.words.map((t,r)=>{const a=r>0&&!/^[,.;:!?)\u2019\u201d]/.test(t.w)?" ":"";return t.shared===null?`${a}<span class="redacted">${h(t.w)}</span>`:t.shared?`${a}<mark>${h(t.w)}</mark>`:`${a}${h(t.w)}`}).join("")}function x(e,t){return`<article class="case" aria-label="${h(t)}">
    <p class="case-id">${h(t)} <span class="mono">${h(e.id)}</span></p>
    <p class="sentence">${j(e)}</p>
    <dl class="pair-list facts">
      <dt>Overlap half</dt><dd>${e.half==="low"?"Lower overlap half":"Higher overlap half"}</dd>
      <dt>Word overlap</dt><dd class="mono">${e.overlap.toFixed(2)}</dd>
      <dt>Label</dt><dd><s class="struck">${h(e.orig_category)}</s> <span class="revised">${h(e.new_category)}</span></dd>
      <dt>Position</dt><dd>sentence ${e.position} of ${e.n_sent}</dd>
    </dl>
  </article>`}function A(e){const t=[["verigray","VeriGray"],["farebio","FaRE-Bio"]],r=Math.max(...t.flatMap(([p])=>[e[p][0]/e[p][1],e[p][2]/e[p][3]])),a=560,s=92,i=132,c=(p,u,y,f)=>`<rect class="${y}" x="${i}" y="${p}" width="${(a-i-190)*u/r}" height="24"></rect><text class="bar-label" x="${i+(a-i-190)*u/r+8}" y="${p+17}">${f}</text>`,S=t.map(([p,u],y)=>{const[f,v,b,w]=e[p],g=16+y*s;return`<text class="row-label" x="0" y="${g+30}">${u}</text>
      ${c(g,f/v,"bar-low",`lower half, ${f} of ${v}`)}
      ${c(g+32,b/w,"bar-high",`higher half, ${b} of ${w}`)}`}).join("");return`<figure class="chart">
    <div class="scroll-region" tabindex="0" role="region" aria-label="Chart of revision counts by overlap half">
      <svg viewBox="0 0 ${a} ${16+t.length*s}" role="img" aria-labelledby="chart-title">
        <title id="chart-title">Sentences first labeled faithful and later revised to unfaithful, lower against higher word overlap half, per dataset</title>
        ${S}
      </svg>
    </div>
    <figcaption>Bar length is the share revised within each half. Ink: lower overlap half. Grey: higher overlap half.</figcaption>
  </figure>`}function _(e){const t=e.cases,r=e.strata,a=new Map(t.map(n=>[n.id,n])),s=t.filter(n=>n.half==="low"),i=F(C,{a:s[0].id,b:t[t.length-1].id});a.has(i.a)||(i.a=s[0].id),a.has(i.b)||(i.b=t[t.length-1].id);const c=a.get("vg-150-6")??s[0],S=n=>t.map(o=>`<option value="${o.id}"${o.id===n?" selected":""}>${o.id}, ${o.half} half</option>`).join(""),p=Number(e.redactions_total);d.innerHTML=`
  <header class="lead">
    <p class="kicker">A study of the released files from Zhong, Liu and Litman (LAW 2026)</p>
    <h1>When a summary sentence shares fewer words with its source, is its "faithful" label more often wrong?</h1>
    <section aria-labelledby="paper-showed">
      <h2 id="paper-showed" class="small-h">What the paper showed, across three long-form summary benchmarks</h2>
      <p>The authors re-checked sentence labels in StorySumm, VeriGray and FaRE-Bio and found sentences marked faithful that were not. FaRE-Bio had the highest revision rate and VeriGray the lowest.</p>
    </section>
    <section aria-labelledby="our-result">
      <h2 id="our-result" class="small-h">Our test, on sentences first labeled faithful in VeriGray and FaRE-Bio</h2>
      <p class="finding">${l(e,"C1")}</p>
      <p>${l(e,"C2")}</p>
      <p class="control"><span class="tag">Control</span> ${l(e,"C4")}</p>
    </section>
    <section class="saved" aria-labelledby="saved-h">
      <h2 id="saved-h" class="small-h">One saved case: a revised VeriGray sentence from the lower overlap half</h2>
      ${x(c,"Saved case")}
      <p class="note">Highlighted words also appear in the source article. The struck label is the original one; beside it is the revised label.</p>
    </section>
    <p><a class="action" href="#viewer-h">Open the case viewer</a></p>
  </header>

  <section aria-labelledby="paper-h">
    <h2 id="paper-h">The paper: re-annotating faithfulness labels in long-form summaries</h2>
    <p>Long-form summary benchmarks label each summary sentence as faithful or not to its source. The paper asks how reliable those labels are. The authors re-annotated sentences in three benchmarks, using one main adjudicator with language model votes as a second check, and sorted the revisions into categories such as hedging removal. They released the original and revised labels.</p>
    <h3>What we reproduced from the released files (revision counts, Table 2)</h3>
    <p>${l(e,"C7")}</p>
    <p>${l(e,"C8")}</p>
    <p>We read the count differences as a difference between the released files and the files behind the table; the cause was not found. The paper's checker results (Table 4) were not rerun.</p>
  </section>

  <section aria-labelledby="ext-h">
    <h2 id="ext-h">Our extension: word overlap and revision among sentences first labeled faithful</h2>
    <p>For each sentence first labeled faithful we computed word overlap: the share of its words that also occur in the source. Within each dataset we split sentences at the median into a lower and a higher overlap half and counted how many in each half were later revised to unfaithful. The protocol, code and target were sealed before the run.</p>
    <h3>Revision counts by overlap half, VeriGray and FaRE-Bio</h3>
    <p>${l(e,"C3")}</p>
    ${A(r)}
    <h3>Per dataset rate ratios, VeriGray and FaRE-Bio</h3>
    <p>${l(e,"C5")}</p>
    <h3>Control: position in the summary, same sentences</h3>
    <p>${l(e,"C4")}</p>
    <h3>Mechanism check: hedging removal in FaRE-Bio revisions</h3>
    <p>${l(e,"C6")}</p>
  </section>

  <section aria-labelledby="viewer-h" class="viewer">
    <h2 id="viewer-h">Case viewer: revised VeriGray sentences from both overlap halves</h2>
    <p>Each case is a VeriGray sentence that was first labeled faithful and later revised. Pick two cases to compare their overlap, labels and position, then export a note.</p>
    <p class="note" id="redaction-note">Redacted: runs of capitalised words that may be full personal names, plus any email address or phone number, were replaced in ${p} places before publishing. Highlights and overlap were computed on the original text. FaRE-Bio sentences are not shown because their licence was not read.</p>
    <div class="controls">
      <label>First case <select id="case-a">${S(i.a)}</select></label>
      <label>Second case <select id="case-b">${S(i.b)}</select></label>
    </div>
    <div class="playbar">
      <button id="play" type="button">Play the lower half cases once</button>
      <button id="pause" type="button">Pause</button>
      <span id="playstate" class="mono" aria-live="polite">paused</span>
    </div>
    <div class="compare stack-grid">
      <div id="slot-a"></div>
      <div id="slot-b"></div>
    </div>
    <p id="diff" class="diff" aria-live="polite"></p>
    <p><button id="export" type="button">Export case note (JSON)</button></p>
    <p class="note">The note carries the data hash and claim ids. Check it with <span class="mono">python3 website/tools/check_export.py note.json</span>.</p>
  </section>

  <details>
    <summary>Methods and limits</summary>
    <p>Word overlap is plain unigram precision against the whole source document. The rate ratio is Mantel-Haenszel, stratified by dataset. StorySumm was used only as a development slice.</p>
    <p>${l(e,"C12")}</p>
    <p>${l(e,"C10")}</p>
    <p>${l(e,"C13")}</p>
  </details>
  <details>
    <summary>Evidence and checks</summary>
    <ul class="evidence">${e.claims.map(n=>`<li><span class="mono">${h(n.id)}</span> <span class="label">${h(String(n.label??""))}</span> ${h(n.text)}</li>`).join("")}</ul>
    <p>${l(e,"C9")}</p>
    <p>${l(e,"C11")}</p>
  </details>
  <details>
    <summary>Sources and licences</summary>
    <ul>
      <li>Zhong, Liu and Litman, "Revisiting Faithfulness Annotations for Long-form Summaries", LAW 2026, <a href="https://aclanthology.org/2026.law-main.12.pdf">ACL Anthology PDF</a>.</li>
      <li>Released annotations: <a href="https://github.com/cs329yangzhong/faithfulEval4LongSumm">faithfulEval4LongSumm</a>, Apache 2.0, commit 36514bc.</li>
      <li>VeriGray annotations (Ding et al.): <a href="https://huggingface.co/datasets/Ding-Qiang/veri-gray">dataset card</a>, CC BY-NC-SA 4.0. The case sentences shown here come from it, redacted as noted.</li>
      <li>StorySumm (Subbiah et al.), MIT. FaRE-Bio (Fang et al.), licence not read, so its text is not shown.</li>
      <li>Design review used the unslop signs list by Damir Sokolovsky, CC BY 4.0.</li>
    </ul>
  </details>`;const u=d.querySelector("#case-a"),y=d.querySelector("#case-b"),f=()=>{const n=a.get(u.value),o=a.get(y.value);d.querySelector("#slot-a").innerHTML=x(n,"First case"),d.querySelector("#slot-b").innerHTML=x(o,"Second case");const T=Math.abs(n.overlap-o.overlap).toFixed(2);d.querySelector("#diff").textContent=n.id===o.id?"Both slots show the same case.":`Overlap differs by ${T}. ${n.half===o.half?"Both cases sit in the same half.":"The cases sit in different halves."}`,M(C,{a:n.id,b:o.id})};u.addEventListener("change",f),y.addEventListener("change",f),f();const v=d.querySelector("#play"),b=d.querySelector("#pause"),w=d.querySelector("#playstate"),g=new O(s.length,1200,n=>{u.value=s[n].id,f()},n=>{w.textContent=n}),L=()=>{v.hidden=$.matches,b.hidden=$.matches,w.hidden=$.matches};L(),$.addEventListener("change",L),v.addEventListener("click",()=>g.play()),b.addEventListener("click",()=>g.pause()),d.querySelector("#export").addEventListener("click",()=>{const n=o=>({id:o.id,half:o.half,overlap:o.overlap,orig_category:o.orig_category,new_category:o.new_category,position:o.position});R("faithfulness-case-note.json",{kind:"case-note",cases:[n(a.get(u.value)),n(a.get(y.value))]},e,["C1","C2","C3"])})}async function k(){m.setAttribute("aria-busy","true"),m.textContent="Loading saved results",m.hidden=!1,E.hidden=!0;try{const e=await B();_(e),d.hidden=!1,d.setAttribute("data-ready",""),m.setAttribute("aria-busy","false"),m.textContent="Saved results loaded",m.hidden=!0}catch{m.setAttribute("aria-busy","false"),m.textContent="",E.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{k()});k();
