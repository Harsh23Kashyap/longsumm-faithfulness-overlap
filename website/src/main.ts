import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface Word { w: string; shared: boolean | null }
interface Case { id: string; half: "low" | "high"; overlap: number; position: number; n_sent: number; orig_category: string; new_category: string; words: Word[]; redactions: number }
type Strata = Record<string, [number, number, number, number]>;

const PREFS_KEY = "longsumm-faithfulness-viewer";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string) => s.replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[ch]!);

function claimText(data: StudyData, id: string): string {
  const c = data.claims.find((x) => x.id === id);
  if (!c) throw new Error(`missing claim ${id}`);
  return esc(c.text);
}

function sentence(c: Case): string {
  return c.words.map((w, i) => {
    const glue = i > 0 && !/^[,.;:!?)\u2019\u201d]/.test(w.w) ? " " : "";
    if (w.shared === null) return `${glue}<span class="redacted">${esc(w.w)}</span>`;
    return w.shared ? `${glue}<mark>${esc(w.w)}</mark>` : `${glue}${esc(w.w)}`;
  }).join("");
}

function caseCard(c: Case, heading: string): string {
  return `<article class="case" aria-label="${esc(heading)}">
    <p class="case-id">${esc(heading)} <span class="mono">${esc(c.id)}</span></p>
    <p class="sentence">${sentence(c)}</p>
    <dl class="pair-list facts">
      <dt>Overlap half</dt><dd>${c.half === "low" ? "Lower overlap half" : "Higher overlap half"}</dd>
      <dt>Word overlap</dt><dd class="mono">${c.overlap.toFixed(2)}</dd>
      <dt>Label</dt><dd><s class="struck">${esc(c.orig_category)}</s> <span class="revised">${esc(c.new_category)}</span></dd>
      <dt>Position</dt><dd>sentence ${c.position} of ${c.n_sent}</dd>
    </dl>
  </article>`;
}

function chart(strata: Strata): string {
  const rows = [["verigray", "VeriGray"], ["farebio", "FaRE-Bio"]] as const;
  const max = Math.max(...rows.flatMap(([k]) => [strata[k][0] / strata[k][1], strata[k][2] / strata[k][3]]));
  const w = 560, rowH = 92, pad = 132;
  const bar = (y: number, v: number, cls: string, label: string) =>
    `<rect class="${cls}" x="${pad}" y="${y}" width="${((w - pad - 190) * v) / max}" height="24"></rect><text class="bar-label" x="${pad + ((w - pad - 190) * v) / max + 8}" y="${y + 17}">${label}</text>`;
  const body = rows.map(([k, name], i) => {
    const [a, n1, c, n0] = strata[k];
    const y = 16 + i * rowH;
    return `<text class="row-label" x="0" y="${y + 30}">${name}</text>
      ${bar(y, a / n1, "bar-low", `lower half, ${a} of ${n1}`)}
      ${bar(y + 32, c / n0, "bar-high", `higher half, ${c} of ${n0}`)}`;
  }).join("");
  return `<figure class="chart">
    <div class="scroll-region" tabindex="0" role="region" aria-label="Chart of revision counts by overlap half">
      <svg viewBox="0 0 ${w} ${16 + rows.length * rowH}" role="img" aria-labelledby="chart-title">
        <title id="chart-title">Sentences first labeled faithful and later revised to unfaithful, lower against higher word overlap half, per dataset</title>
        ${body}
      </svg>
    </div>
    <figcaption>Bar length is the share revised within each half. Ink: lower overlap half. Grey: higher overlap half.</figcaption>
  </figure>`;
}

function render(data: StudyData): void {
  const cases = data.cases as Case[];
  const strata = data.strata as Strata;
  const byId = new Map(cases.map((c) => [c.id, c]));
  const lowFirst = cases.filter((c) => c.half === "low");
  const prefs = readPrefs(PREFS_KEY, { a: lowFirst[0].id, b: cases[cases.length - 1].id });
  if (!byId.has(prefs.a)) prefs.a = lowFirst[0].id;
  if (!byId.has(prefs.b)) prefs.b = cases[cases.length - 1].id;
  const example = byId.get("vg-150-6") ?? lowFirst[0];
  const options = (sel: string) => cases.map((c) => `<option value="${c.id}"${c.id === sel ? " selected" : ""}>${c.id}, ${c.half} half</option>`).join("");
  const redactions = Number(data.redactions_total);

  app.innerHTML = `
  <header class="lead">
    <p class="kicker">A study of the released files from Zhong, Liu and Litman (LAW 2026)</p>
    <h1>When a summary sentence shares fewer words with its source, is its "faithful" label more often wrong?</h1>
    <section aria-labelledby="paper-showed">
      <h2 id="paper-showed" class="small-h">What the paper showed, across three long-form summary benchmarks</h2>
      <p>The authors re-checked sentence labels in StorySumm, VeriGray and FaRE-Bio and found sentences marked faithful that were not. FaRE-Bio had the highest revision rate and VeriGray the lowest.</p>
    </section>
    <section aria-labelledby="our-result">
      <h2 id="our-result" class="small-h">Our test, on sentences first labeled faithful in VeriGray and FaRE-Bio</h2>
      <p class="finding">${claimText(data, "C1")}</p>
      <p>${claimText(data, "C2")}</p>
      <p class="control"><span class="tag">Control</span> ${claimText(data, "C4")}</p>
    </section>
    <section class="saved" aria-labelledby="saved-h">
      <h2 id="saved-h" class="small-h">One saved case: a revised VeriGray sentence from the lower overlap half</h2>
      ${caseCard(example, "Saved case")}
      <p class="note">Highlighted words also appear in the source article. The struck label is the original one; beside it is the revised label.</p>
    </section>
    <p><a class="action" href="#viewer-h">Open the case viewer</a></p>
  </header>

  <section aria-labelledby="paper-h">
    <h2 id="paper-h">The paper: re-annotating faithfulness labels in long-form summaries</h2>
    <p>Long-form summary benchmarks label each summary sentence as faithful or not to its source. The paper asks how reliable those labels are. The authors re-annotated sentences in three benchmarks, using one main adjudicator with language model votes as a second check, and sorted the revisions into categories such as hedging removal. They released the original and revised labels.</p>
    <h3>What we reproduced from the released files (revision counts, Table 2)</h3>
    <p>${claimText(data, "C7")}</p>
    <p>${claimText(data, "C8")}</p>
    <p>We read the count differences as a difference between the released files and the files behind the table; the cause was not found. The paper's checker results (Table 4) were not rerun.</p>
  </section>

  <section aria-labelledby="ext-h">
    <h2 id="ext-h">Our extension: word overlap and revision among sentences first labeled faithful</h2>
    <p>For each sentence first labeled faithful we computed word overlap: the share of its words that also occur in the source. Within each dataset we split sentences at the median into a lower and a higher overlap half and counted how many in each half were later revised to unfaithful. The protocol, code and target were sealed before the run.</p>
    <h3>Revision counts by overlap half, VeriGray and FaRE-Bio</h3>
    <p>${claimText(data, "C3")}</p>
    ${chart(strata)}
    <h3>Per dataset rate ratios, VeriGray and FaRE-Bio</h3>
    <p>${claimText(data, "C5")}</p>
    <h3>Control: position in the summary, same sentences</h3>
    <p>${claimText(data, "C4")}</p>
    <h3>Mechanism check: hedging removal in FaRE-Bio revisions</h3>
    <p>${claimText(data, "C6")}</p>
  </section>

  <section aria-labelledby="viewer-h" class="viewer">
    <h2 id="viewer-h">Case viewer: revised VeriGray sentences from both overlap halves</h2>
    <p>Each case is a VeriGray sentence that was first labeled faithful and later revised. Pick two cases to compare their overlap, labels and position, then export a note.</p>
    <p class="note" id="redaction-note">Redacted: runs of capitalised words that may be full personal names, plus any email address or phone number, were replaced in ${redactions} places before publishing. Highlights and overlap were computed on the original text. FaRE-Bio sentences are not shown because their licence was not read.</p>
    <div class="controls">
      <label>First case <select id="case-a">${options(prefs.a)}</select></label>
      <label>Second case <select id="case-b">${options(prefs.b)}</select></label>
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
    <p>${claimText(data, "C12")}</p>
    <p>${claimText(data, "C10")}</p>
    <p>${claimText(data, "C13")}</p>
  </details>
  <details>
    <summary>Evidence and checks</summary>
    <ul class="evidence">${data.claims.map((c) => `<li><span class="mono">${esc(c.id)}</span> <span class="label">${esc(String((c as { label?: string }).label ?? ""))}</span> ${esc(c.text)}</li>`).join("")}</ul>
    <p>${claimText(data, "C9")}</p>
    <p>${claimText(data, "C11")}</p>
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
  </details>`;

  const selA = app.querySelector<HTMLSelectElement>("#case-a")!;
  const selB = app.querySelector<HTMLSelectElement>("#case-b")!;
  const draw = () => {
    const a = byId.get(selA.value)!, b = byId.get(selB.value)!;
    app.querySelector("#slot-a")!.innerHTML = caseCard(a, "First case");
    app.querySelector("#slot-b")!.innerHTML = caseCard(b, "Second case");
    const gap = Math.abs(a.overlap - b.overlap).toFixed(2);
    app.querySelector("#diff")!.textContent = a.id === b.id ? "Both slots show the same case." :
      `Overlap differs by ${gap}. ${a.half === b.half ? "Both cases sit in the same half." : "The cases sit in different halves."}`;
    writePrefs(PREFS_KEY, { a: a.id, b: b.id });
  };
  selA.addEventListener("change", draw);
  selB.addEventListener("change", draw);
  draw();

  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = app.querySelector<HTMLButtonElement>("#pause")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;
  const playback = new Playback(lowFirst.length, 1200, (i) => { selA.value = lowFirst[i].id; draw(); }, (s) => { playState.textContent = s; });
  const syncMotion = () => { playBtn.hidden = reducedMotion.matches; pauseBtn.hidden = reducedMotion.matches; playState.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playBtn.addEventListener("click", () => playback.play());
  pauseBtn.addEventListener("click", () => playback.pause());

  app.querySelector("#export")!.addEventListener("click", () => {
    const pick = (c: Case) => ({ id: c.id, half: c.half, overlap: c.overlap, orig_category: c.orig_category, new_category: c.new_category, position: c.position });
    downloadJson("faithfulness-case-note.json", { kind: "case-note", cases: [pick(byId.get(selA.value)!), pick(byId.get(selB.value)!)] }, data, ["C1", "C2", "C3"]);
  });
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
