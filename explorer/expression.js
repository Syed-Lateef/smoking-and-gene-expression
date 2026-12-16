// Shared text and layout for both versions of the project.
const panel = (title, content) => ({
  title,
  html: `<div class="study insight ge-study">${content}</div>`,
});
const live = (id) => `<div data-view="${id}" aria-live="polite"></div>`;
const choose = (key, label) =>
  `<label class="ge-select">${label}<select data-control="${key}"></select></label>`;
export const card = (body) => `<div class="ge-card">${body}</div>`;
const pair = (a, b) =>
  `<div class="ge-pair"><div>${a}</div><div>${b}</div></div>`;

// The illustration explains what the instrument measured. No sequence is inferred from the readings.
function diagram() {
  const wave = (x, k) => 40 + 22 * Math.sin((x / 108) * Math.PI * 2 * k);
  const series = (k) =>
    Array.from({ length: 109 }, (_, x) => x + 6 + "," + wave(x, k)).join(" ");
  const rungs = Array.from(
    { length: 17 },
    (_, i) =>
      `<line x1="${12 + i * 6}" x2="${12 + i * 6}" y1="${wave(6 + i * 6, 1)}" y2="${wave(6 + i * 6, -1)}"/>`,
  ).join("");
  const dots = Array.from(
    { length: 28 },
    (_, i) =>
      `<circle cx="${298 + (i % 7) * 12}" cy="${22 + Math.floor(i / 7) * 12}" r="4" opacity="${0.18 + ((i * 7) % 11) / 14}"/>`,
  ).join("");
  return `<div class="ge-figure"><svg viewBox="0 0 388 82" aria-hidden="true">
 <g stroke="#779cc7" stroke-width="2">${rungs}</g>
 <g fill="none" stroke-width="4" stroke-linecap="round"><polyline points="${series(1)}" stroke="#8bb7ff"/><polyline points="${series(-1)}" stroke="#5be5cf"/>
 <path d="M172 51 Q185 4 199 39 T230 30" stroke="#5be5cf"/>
 <path stroke="#d2e7ff" stroke-width="2" d="M125 40h22m-6-6 6 6-6 6M249 40h22m-6-6 6 6-6 6"/></g>
 <g fill="#68efd9">${dots}</g></svg>
 <div><span>DNA</span><span>RNA copies</span><span>Signal</span></div></div>`;
}

export function expressionPanels() {
  return [
    panel(
      "Overview",
      `<h3>Does the link between smoking and gene activity differ for men and women?</h3>
 ${pair(
   `<h4>What does “gene activity” mean?</h4>
 <p>Think of DNA as a book of instructions. When a cell uses a gene, it makes RNA copies of that instruction. The amount of RNA gives us a clue about how active the gene is.</p>
 ${diagram()}
 <p>Researchers measured RNA in blood samples from 48 people. A chip called a microarray gave a signal for each measurement. A higher reading generally means more RNA for that measurement. Labels such as GPR15 are short names for genes.</p>
 <aside>Compare smokers with non-smokers among men. Do the same among women. The question is whether those two gaps differ.</aside>`,
   card(
     `${choose("row", "Choose a gene")}${live("row")}<small>Each bar shows the average of 12 samples in normalised signal units. Compare bars within one gene. These numbers are neither percentages nor health scores.</small>`,
   ),
 )}
 <div class="ge-note"><b>What held up?</b> Of 32,016 measurements, 597 stood out when checked individually at 0.05. None passed the check for testing thousands at once. That leaves the question open.</div>
 <p class="ge-sources"><a href="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE47415" target="_blank" rel="noopener noreferrer">GSE47415 study ↗</a> · <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC4303254/" target="_blank" rel="noopener noreferrer">Paul &amp; Amundson, 2014 ↗</a></p>`,
    ),
    panel(
      "Data",
      `<h3>What did the researchers measure?</h3>
 ${pair(
   `<h4>48 people, four groups</h4>
 <p>Each column in the course file represents one blood sample. Each row represents one spot on the chip, called a probe. Several probes can measure the same gene.</p>
 <p>Select a group to see how the 12 readings behind its average are spread out. Each dot represents one sample.</p>
 <div class="ge-groups" data-groups></div>
 <small>Each group contains different people. These are comparisons between people, not changes tracked over time.</small>`,
   card(`${choose("sample-row", "Gene")}${live("distribution")}`),
 )}
 <div class="ge-divider"></div>
 ${pair(`<h4>From the course file to the test</h4><p>I used the GeneSpring file supplied for my IISc coursework. The signals were already normalised, so the sample columns were on a comparable scale.</p><p>I kept rows with a gene label and usable variation. If all 48 readings are identical, there’s no variation to estimate the uncertainty.</p>`, live("audit"))}
 <h4>Would keeping the unnamed rows change the conclusion?</h4>${live("coverage")}
 <p class="ge-note">The published summary holds four averages and a measure of variation for each retained row. The five examples also have counts by signal range. No individual records are needed to reproduce the tests.</p>`,
    ),
    panel(
      "Method",
      `<h3>How do we compare two gaps?</h3>
 ${pair(
   `<h4>1. Find the gap within each group</h4>
 <p>Subtract the non-smoker average from the smoker average. A positive number means the smokers had a higher reading. A negative number means they had a lower one.</p>
 <div data-view="arithmetic"></div>
 <h4>2. Compare the gaps</h4><p>Subtract the men’s gap from the women’s gap. If the two gaps match, this answer is zero, even when smokers in both groups have much higher readings. Statisticians call this comparison an <b>interaction</b>.</p>`,
   card(`${choose("method-row", "Follow a gene")}${live("gaps")}`),
 )}
 <div class="ge-divider"></div>
 ${pair(
   `<h4>3. How unusual is the difference?</h4><p>With only 12 people per group, even groups drawn from similar populations can have different averages. The <b>standard error</b> estimates how much the difference between gaps would vary across repeated samples.</p>
 ${live("uncertainty")}
 <details><summary>See the statistical calculation</summary><div data-view="formula"></div></details>`,
   card(
     `<h4>All 32,016 tests</h4><p>Each bar counts measurements in a range of p-values. Shorter bars mean fewer measurements. Select a bar or move the slider.</p><div class="ge-hist" data-hist></div><div class="ge-axis"><span>0</span><span>0.5</span><span>1</span></div><label class="ge-slider">p-value range<input type="range" min="1" max="20" value="1" data-control="bin"></label>${live("bin")}`,
   ),
 )}
 <div class="ge-note">A p-value tells us how often a difference at least this extreme would appear if the underlying gaps were equal and the model assumptions held. It does not give the probability that smoking caused a change.</div>`,
    ),
    panel(
      "Results",
      `<h3>Why did 597 possible leads become zero?</h3>
 ${pair(
   `<h4>One question, thousands of chances</h4><p>Imagine flipping many coins. Even if every coin is fair, a few may show long streaks of heads. With 32,016 measurements, some differences can look unusual by chance too.</p>
 <p>The first check asks whether each p-value is at or below the cutoff. The second accounts for how many tests we tried. A smaller cutoff requires stronger evidence. Try changing it.</p>
 <aside>At 0.05, the second check aims to keep the average share of false leads among reported findings at or below 5% under its assumptions. It cannot tell us which individual leads are false.</aside>`,
   card(`${choose("cutoff", "Cutoff")}${live("cutoff")}`),
 )}
 <div class="ge-divider"></div>
 ${pair(
   `<h4>How the second check works</h4>
 <p>I sorted all p-values from smallest to largest. The first has rank 1. The Benjamini–Hochberg method sets a different limit for each rank. I checked every rank and looked for the last one that met its limit.</p>
 <p>If a rank qualifies, we keep it and everything earlier. Here no rank qualified at any of the four cutoffs. Explore a few ranks to see how the comparison works.</p>`,
   card(`${choose("rank", "Inspect rank")}${live("rank")}`),
 )}
 <div class="ge-note"><b>What can we conclude?</b> This analysis found no reliable evidence that the smoking gap differed by sex. A similar gap in both groups could still exist. A small difference could also be hard to detect with 12 people in each group.</div>
 <p>These observations cannot establish cause and effect. Blood cell composition, age and other differences could contribute. This reanalysis uses one specific test and adjustment. The original paper also examined other questions.</p>`,
    ),
  ];
}
