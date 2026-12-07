import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

type Arm = "q0" | "step_only" | "q1";
interface ArmResult { variance_pct2: number; average_pct: number; worst10_pct: number; best10_pct: number; high_loss_share: number; device_acc: number[] }
interface SeedResult { seed: number; D: number; q0_minus_q1: number; arms: Record<Arm, ArmResult> }
interface Interval { n: number; mean: number; sd: number; ci95: [number, number] }
type Study = StudyData & { rounds: number; arms: Arm[]; seeds: SeedResult[]; D: Interval };

const ARM_LABEL: Record<Arm, string> = { q0: "q = 0", step_only: "step_only", q1: "q = 1" };
const PREFS_KEY = "qfedavg-step-bench";
const CARD_CLAIMS = ["C1", "C2", "C3"];
const SVG = "http://www.w3.org/2000/svg";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const pct = (x: number) => (x * 100).toFixed(1) + "%";
const f1 = (x: number) => x.toFixed(1);

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
}
function svg(tag: string, attrs: Record<string, string | number>): SVGElement {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  return node;
}

function meanSd(xs: number[]): [number, number] {
  const m = xs.reduce((a, b) => a + b, 0) / xs.length;
  const v = xs.reduce((a, b) => a + (b - m) ** 2, 0) / xs.length;
  return [m, Math.sqrt(v)];
}

// One tick per device on a shared 0 to 100% rule, one row per arm, a band at mean plus and minus one sd.
function ruler(seed: SeedResult, arms: Arm[], selected: number | null, title: string): SVGElement {
  const W = 640, left = 92, right = 16, rowH = 46, top = 10;
  const H = top + rowH * arms.length + 30;
  const x = (a: number) => left + a * (W - left - right);
  const root = svg("svg", { viewBox: `0 0 ${W} ${H}`, class: "ruler", role: "img", "aria-label": title });
  const t = svg("title", {});
  t.textContent = title;
  root.appendChild(t);
  arms.forEach((arm, i) => {
    const y = top + i * rowH;
    const acc = seed.arms[arm].device_acc;
    const [m, sd] = meanSd(acc);
    root.appendChild(svg("rect", { x: x(Math.max(0, m - sd)), y: y + 30, width: x(Math.min(1, m + sd)) - x(Math.max(0, m - sd)), height: 4, class: `band band-${arm}` }));
    root.appendChild(svg("line", { x1: left, x2: W - right, y1: y + 22, y2: y + 22, class: "rule" }));
    const label = svg("text", { x: 0, y: y + 20, class: "row-label" });
    label.textContent = ARM_LABEL[arm];
    root.appendChild(label);
    acc.forEach((a, d) => {
      const on = d === selected;
      root.appendChild(svg("line", { x1: x(a), x2: x(a), y1: on ? y + 2 : y + 10, y2: on ? y + 28 : y + 22, class: on ? "tick tick-on" : `tick tick-${arm}` }));
    });
  });
  const axisY = top + rowH * arms.length + 4;
  for (const v of [0, 0.25, 0.5, 0.75, 1]) {
    root.appendChild(svg("line", { x1: x(v), x2: x(v), y1: axisY, y2: axisY + 5, class: "rule" }));
    const lab = svg("text", { x: x(v), y: axisY + 20, class: "axis-label", "text-anchor": v === 0 ? "start" : v === 1 ? "end" : "middle" });
    lab.textContent = `${Math.round(v * 100)}%`;
    root.appendChild(lab);
  }
  return root;
}

function gapChart(data: Study): SVGElement {
  const W = 640, left = 70, right = 24, H = 120;
  const max = Math.ceil(Math.max(data.D.ci95[1], ...data.seeds.map((s) => s.D)) / 100) * 100;
  const x = (v: number) => left + (v / max) * (W - left - right);
  const root = svg("svg", { viewBox: `0 0 ${W} ${H}`, class: "gap", role: "img", "aria-label": `Gap per seed, mean ${f1(data.D.mean)} with 95% interval ${f1(data.D.ci95[0])} to ${f1(data.D.ci95[1])}` });
  for (let v = 0; v <= max; v += 100) {
    root.appendChild(svg("line", { x1: x(v), x2: x(v), y1: 14, y2: 84, class: v === 0 ? "rule" : "grid" }));
    const lab = svg("text", { x: x(v), y: 104, class: "axis-label", "text-anchor": "middle" });
    lab.textContent = String(v);
    root.appendChild(lab);
  }
  const rowLab = svg("text", { x: 0, y: 40, class: "row-label" });
  rowLab.textContent = "per seed";
  root.appendChild(rowLab);
  const meanLab = svg("text", { x: 0, y: 70, class: "row-label" });
  meanLab.textContent = "mean";
  root.appendChild(meanLab);
  for (const s of data.seeds) {
    const c = svg("circle", { cx: x(s.D), cy: 36, r: 6, class: "seed-dot" });
    const t = svg("title", {});
    t.textContent = `Data seed ${s.seed}: ${f1(s.D)}`;
    c.appendChild(t);
    root.appendChild(c);
  }
  root.appendChild(svg("line", { x1: x(data.D.ci95[0]), x2: x(data.D.ci95[1]), y1: 66, y2: 66, class: "ci" }));
  root.appendChild(svg("circle", { cx: x(data.D.mean), cy: 66, r: 6, class: "mean-dot" }));
  return root;
}

function render(data: Study): void {
  document.querySelector("#hero-ruler")!.replaceChildren(ruler(data.seeds[0], data.arms, null, `Data seed ${data.seeds[0].seed}, all devices, test accuracy per arm`));
  document.querySelector("#gap-chart")!.replaceChildren(gapChart(data));

  const seedIds = data.seeds.map((s) => s.seed);
  const nDev = data.seeds[0].arms.q0.device_acc.length;
  const saved = readPrefs(PREFS_KEY, { seed: seedIds[0], device: -1, armA: "q1" as Arm, armB: "q0" as Arm });
  const state = {
    seed: seedIds.includes(saved.seed) ? saved.seed : seedIds[0],
    device: Number.isInteger(saved.device) && saved.device >= 0 && saved.device < nDev ? saved.device : -1,
    armA: (data.arms.includes(saved.armA) ? saved.armA : "q1") as Arm,
    armB: (data.arms.includes(saved.armB) ? saved.armB : "q0") as Arm,
  };

  const seedOf = () => data.seeds.find((s) => s.seed === state.seed)!;
  // Default device: the one that gains most from q = 0 to q = 1 on this seed, so the movement is visible.
  const defaultDevice = (s: SeedResult) => s.arms.q1.device_acc.reduce((best, a, d, arr) => (a - s.arms.q0.device_acc[d] > arr[best] - s.arms.q0.device_acc[best] ? d : best), 0);
  if (state.device < 0) state.device = defaultDevice(seedOf());

  const controls = el("div", { class: "bench-controls" });
  const seedGroup = el("div", { class: "seed-list", role: "group", "aria-label": "Data seed" });
  const seedButtons = seedIds.map((id) => {
    const b = el("button", { type: "button", "data-seed": String(id), "aria-pressed": "false" }, `Seed ${id}`);
    b.addEventListener("click", () => { playback.pause(); setSeed(id); });
    seedGroup.appendChild(b);
    return b;
  });
  const seedLabel = el("p", { class: "control-label" }, "Data seed");
  const play = el("button", { type: "button", id: "play" }, "Step through seeds");
  const playState = el("span", { id: "playstate", class: "note" }, "paused");
  const playRow = el("div", { class: "play-row" });
  playRow.append(play, playState);
  if (reducedMotion.matches) play.hidden = true;

  const devLabel = el("label", { for: "device", class: "control-label" }, "Device");
  const devSelect = el("select", { id: "device" });
  for (let d = 0; d < nDev; d++) devSelect.appendChild(el("option", { value: String(d) }, `Device ${d + 1}`));
  const devGroup = el("div", { class: "field" });
  devGroup.append(devLabel, devSelect);

  const armSelect = (id: string, labelText: string) => {
    const wrap = el("div", { class: "field" });
    const lab = el("label", { for: id, class: "control-label" }, labelText);
    const sel = el("select", { id });
    for (const a of data.arms) sel.appendChild(el("option", { value: a }, ARM_LABEL[a]));
    wrap.append(lab, sel);
    return { wrap, sel };
  };
  const A = armSelect("armA", "Compare arm");
  const B = armSelect("armB", "against arm");
  const compareFields = el("div", { class: "compare-fields" });
  compareFields.append(A.wrap, B.wrap);

  const exportBtn = el("button", { type: "button", id: "export", class: "primary" }, "Export comparison card");

  controls.append(seedLabel, seedGroup, playRow, devGroup, compareFields, exportBtn);

  const view = el("div", { class: "bench-view" });
  const seedTitle = el("h3", { id: "seed-title" });
  const rulerSlot = el("div", { class: "ruler-slot" });
  const evidenceH = el("h4", {}, "Evidence for the selected device and seed");
  const evidence = el("dl", { class: "pair-list", id: "evidence" });
  const compareH = el("h4", {}, "Arm comparison across every device on this seed");
  const compare = el("p", { id: "compare", "aria-live": "polite" });
  view.append(seedTitle, rulerSlot, evidenceH, evidence, compareH, compare);

  const layout = el("div", { class: "bench" });
  layout.append(controls, view);
  app.replaceChildren(layout);

  function compareCounts(s: SeedResult) {
    const a = s.arms[state.armA].device_acc, b = s.arms[state.armB].device_acc;
    let higher = 0, lower = 0, same = 0;
    a.forEach((v, d) => { if (v > b[d] + 1e-12) higher++; else if (v < b[d] - 1e-12) lower++; else same++; });
    return { higher, lower, same, variance_gap: s.arms[state.armA].variance_pct2 - s.arms[state.armB].variance_pct2 };
  }

  function draw(): void {
    const s = seedOf();
    seedButtons.forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.seed) === s.seed)));
    devSelect.value = String(state.device);
    A.sel.value = state.armA;
    B.sel.value = state.armB;
    seedTitle.textContent = `Data seed ${s.seed}, device ${state.device + 1}, ${data.rounds.toLocaleString("en-US")} rounds`;
    rulerSlot.replaceChildren(ruler(s, data.arms, state.device, `Data seed ${s.seed}: all devices per arm, device ${state.device + 1} drawn tall`));
    const rows: [string, string][] = data.arms.map((arm) => [
      `${ARM_LABEL[arm]}`,
      `device ${pct(s.arms[arm].device_acc[state.device])}; seed variance ${f1(s.arms[arm].variance_pct2)}, average ${f1(s.arms[arm].average_pct)}%, high-loss weight share ${s.arms[arm].high_loss_share.toFixed(3)}`,
    ]);
    rows.push(["Gap on this seed", `step_only minus q = 1 variance: ${f1(s.D)}`]);
    evidence.replaceChildren(...rows.flatMap(([k, v]) => [el("dt", {}, k), el("dd", {}, v)]));
    const c = compareCounts(s);
    compare.textContent = state.armA === state.armB
      ? `Pick two different arms to compare.`
      : `${ARM_LABEL[state.armA]} against ${ARM_LABEL[state.armB]}: ${c.higher} of ${nDev} devices higher, ${c.lower} lower, ${c.same} unchanged; variance ${c.variance_gap >= 0 ? "higher" : "lower"} by ${f1(Math.abs(c.variance_gap))} percent squared.`;
    exportBtn.disabled = state.armA === state.armB;
    writePrefs(PREFS_KEY, state);
  }

  function setSeed(id: number): void {
    state.seed = id;
    draw();
  }

  devSelect.addEventListener("change", () => { state.device = Number(devSelect.value); draw(); });
  A.sel.addEventListener("change", () => { state.armA = A.sel.value as Arm; draw(); });
  B.sel.addEventListener("change", () => { state.armB = B.sel.value as Arm; draw(); });

  const playback = new Playback(seedIds.length, 1000, (i) => setSeed(seedIds[i]), (st) => {
    playState.textContent = st;
    play.textContent = st === "playing" ? "Pause" : "Step through seeds";
  });
  play.addEventListener("click", () => {
    if (play.textContent === "Pause") playback.pause();
    else { if (seedIds.indexOf(state.seed) === seedIds.length - 1) playback.jump(0); playback.play(); }
  });

  exportBtn.addEventListener("click", () => {
    const s = seedOf();
    const c = compareCounts(s);
    downloadJson(`qfedavg-step-card-seed${s.seed}.json`, {
      card: "arm comparison",
      rounds: data.rounds,
      seed: s.seed,
      device: state.device,
      arm_a: state.armA,
      arm_b: state.armB,
      device_acc: { [state.armA]: s.arms[state.armA].device_acc[state.device], [state.armB]: s.arms[state.armB].device_acc[state.device] },
      variance_pct2: { [state.armA]: s.arms[state.armA].variance_pct2, [state.armB]: s.arms[state.armB].variance_pct2 },
      devices_higher: c.higher,
      devices_lower: c.lower,
      devices_unchanged: c.same,
      seed_gap_D: s.D,
    }, data, CARD_CLAIMS);
  });

  draw();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Study;
    if (!Array.isArray(data.seeds) || data.seeds.length === 0) throw new Error("no seeds");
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
