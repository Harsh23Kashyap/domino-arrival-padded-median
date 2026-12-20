import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Side { late_rate_pct: number; mean_wait_ms: number; late_p99_ms: number; late_median_ms: number; ontime_n: number; late_n: number }
interface Pair {
  pair: string; source: string; source_sha256: string; pad_ms: number; eval_probes: number;
  A: Side; B: Side; late_diff_pct: number; wait_diff_ms: number; low_spread_diff_pct: number; high_spread_diff_pct: number;
}

const PREFS_KEY = "domino-arrival-prefs";
const CLAIM_IDS = ["C1", "C4", "C6", "C7", "C8", "C9", "C10"];
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const status = $("#status");
const errorBox = $("#error");
const app = $("#app");
const pairSel = $<HTMLSelectElement>("#pair");
const compareSel = $<HTMLSelectElement>("#compare");

const label = (name: string) => name.replace("-", " to ");
const pct = (v: number) => `${v.toFixed(2)}%`;
const ms = (v: number) => `${v.toFixed(3)} ms`;
const pts = (v: number) => `${v < 0 ? "minus " : "plus "}${Math.abs(v).toFixed(2)} points`;

let data: StudyData;
let pairs: Pair[] = [];
let sorted: Pair[] = [];
let playback: Playback | undefined;

function byName(name: string): Pair { return pairs.find((p) => p.pair === name) ?? sorted[0]; }

function evidenceTable(p: Pair, q: Pair): string {
  const row = (name: string, f: (x: Pair) => string) =>
    `<tr><th scope="row">${name}</th><td>${f(p)}</td><td>${f(q)}</td></tr>`;
  return `<table>
    <caption>Evaluation hour, ${label(p.pair)} against ${label(q.pair)}</caption>
    <thead><tr><th scope="col">Measure</th><th scope="col">${label(p.pair)}</th><th scope="col">${label(q.pair)}</th></tr></thead>
    <tbody>
      ${row("Evaluation probes", (x) => x.eval_probes.toLocaleString("en-US"))}
      ${row("Late rate, A (p95)", (x) => `<span class="ink-a">${pct(x.A.late_rate_pct)}</span>`)}
      ${row("Late rate, B (median plus pad)", (x) => `<span class="ink-b">${pct(x.B.late_rate_pct)}</span>`)}
      ${row("B minus A", (x) => pts(x.late_diff_pct))}
      ${row("Mean hold time, A", (x) => ms(x.A.mean_wait_ms))}
      ${row("Mean hold time, B", (x) => ms(x.B.mean_wait_ms))}
      ${row("Fitted pad", (x) => ms(x.pad_ms))}
      ${row("P99 lateness of late probes, A", (x) => ms(x.A.late_p99_ms))}
      ${row("P99 lateness of late probes, B", (x) => `<span class="ink-late">${ms(x.B.late_p99_ms)}</span>`)}
      ${row("B minus A, low-spread windows", (x) => pts(x.low_spread_diff_pct))}
      ${row("B minus A, high-spread windows", (x) => pts(x.high_spread_diff_pct))}
    </tbody></table>`;
}

function verdict(p: Pair): string {
  const d = p.late_diff_pct;
  const outcome = d < -1 ? "fewer late probes with B by more than 1 point" : d > 1 ? "more late probes with B by more than 1 point" : "within 1 point";
  const hold = Math.abs(p.wait_diff_ms) <= 0.05 ? "mean hold time within 0.05 ms of A" : `mean hold time ${ms(Math.abs(p.wait_diff_ms))} ${p.wait_diff_ms < 0 ? "shorter" : "longer"} than A, outside the 0.05 ms match`;
  const tail = p.B.late_p99_ms > p.A.late_p99_ms ? "a worse P99 tail for B" : "no worse P99 tail for B";
  return `${label(p.pair)}: ${outcome}, ${hold}, and ${tail}.`;
}

function chart(selected: string): string {
  const max = Math.ceil(Math.max(...pairs.map((p) => p.A.late_rate_pct)));
  const min = Math.floor(Math.min(...pairs.map((p) => p.B.late_rate_pct)));
  const W = 720, left = 250, right = 24, rowH = 22, top = 28;
  const H = top + sorted.length * rowH + 16;
  const x = (v: number) => left + ((v - min) / (max - min)) * (W - left - right);
  let grid = "";
  for (let v = min; v <= max; v++) {
    grid += `<line class="grid" x1="${x(v)}" x2="${x(v)}" y1="${top - 8}" y2="${H - 12}"/><text class="axis" x="${x(v)}" y="${top - 12}" text-anchor="middle">${v}%</text>`;
  }
  const rows = sorted.map((p, i) => {
    const y = top + i * rowH + rowH / 2;
    const sel = p.pair === selected ? " sel" : "";
    return `<g class="row${sel}"><rect class="band" x="4" y="${y - rowH / 2 + 1}" width="${W - 8}" height="${rowH - 2}" rx="3"/>
      <text class="name" x="${left - 12}" y="${y + 4}" text-anchor="end">${label(p.pair)}</text>
      <line class="link" x1="${x(p.B.late_rate_pct)}" x2="${x(p.A.late_rate_pct)}" y1="${y}" y2="${y}"/>
      <circle class="dot-a" cx="${x(p.A.late_rate_pct)}" cy="${y}" r="5"/><circle class="dot-b" cx="${x(p.B.late_rate_pct)}" cy="${y}" r="5"/></g>`;
  }).join("");
  return `<svg viewBox="0 0 ${W} ${H}" width="${W}" role="img" aria-labelledby="chart-desc"><desc id="chart-desc">Late rate of A and B for each of ${pairs.length} pairs; B is lower on every row.</desc>${grid}${rows}</svg>`;
}

function render(): void {
  const p = byName(pairSel.value);
  const q = byName(compareSel.value);
  $("#evidence").innerHTML = evidenceTable(p, q);
  $("#readout").textContent = verdict(p);
  $("#chart").innerHTML = chart(p.pair);
  writePrefs(PREFS_KEY, { pair: p.pair, compare: q.pair });
}

function setup(d: StudyData): void {
  data = d;
  pairs = d.pairs as Pair[];
  sorted = [...pairs].sort((a, b) => a.late_diff_pct - b.late_diff_pct);
  const options = sorted.map((p) => `<option value="${p.pair}">${label(p.pair)}</option>`).join("");
  pairSel.innerHTML = options;
  compareSel.innerHTML = options;
  const prefs = readPrefs(PREFS_KEY, { pair: "westus2-francecentral", compare: sorted[sorted.length - 1].pair });
  pairSel.value = pairs.some((p) => p.pair === prefs.pair) ? prefs.pair : sorted[0].pair;
  compareSel.value = pairs.some((p) => p.pair === prefs.compare) ? prefs.compare : sorted[sorted.length - 1].pair;
  pairSel.onchange = render;
  compareSel.onchange = render;
  render();
  playback?.pause();
  playback = new Playback(sorted.length, 700, (i) => { pairSel.value = sorted[i].pair; render(); }, (s) => { $("#playstate").textContent = s; });
}

$("#play").addEventListener("click", () => playback?.play());
$("#pause").addEventListener("click", () => playback?.pause());
$("#export").addEventListener("click", () => {
  const p = byName(pairSel.value);
  const q = byName(compareSel.value);
  downloadJson(`domino-arrival-${p.pair}.json`, { selected: p, compared: q, verdict: verdict(p) }, data, CLAIM_IDS);
});
const syncMotion = () => {
  $("#play").hidden = $("#pause").hidden = reducedMotion.matches;
  if (reducedMotion.matches) playback?.pause();
};
reducedMotion.addEventListener("change", syncMotion);
syncMotion();

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const d = await loadData();
    if (!Array.isArray(d.pairs) || d.pairs.length === 0) throw new Error("no pairs");
    setup(d);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = `Saved results loaded: ${pairs.length} pairs`;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

$("#retry").addEventListener("click", () => void start());
void start();
