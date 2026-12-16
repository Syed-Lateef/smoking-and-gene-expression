import { card } from "./expression.js";
// These same panels run on the portfolio and from the standalone repository.
const n = (value) => value.toLocaleString("en-US");
const f = (value, places = 2) => value.toFixed(places);
const signed = (v) => (v > 0 ? "+" : "") + f(v);
const sample = [
  "Men · non-smokers",
  "Men · smokers",
  "Women · non-smokers",
  "Women · smokers",
];
// Render all bars on an explicit shared scale within their panel.
function bar(label, value, max, tone = "") {
  return `<div class="ge-bar ${tone}"><div><span>${label}</span><b>${tone === "ge-count" ? n(value) : f(value)}</b></div><div class="ge-track"><i style="width:${(100 * value) / max}%"></i></div></div>`;
}
function means(r) {
  const max = Math.ceil(Math.max(...r.means));
  const same = r.men * r.women > 0;
  return `<small>Group averages · scale from 0 to ${max}</small>
 ${r.means.map((v, i) => bar(sample[i], v, max, i % 2 ? "ge-smoker" : "")).join("")}
 <div class="ge-callout"><b>Men ${signed(r.men)} &nbsp; · &nbsp; Women ${signed(r.women)}</b>
 <p>${same ? "Smokers averaged higher readings in both groups." : "Smokers averaged higher readings in one group and lower in the other."} The women’s gap minus the men’s is <b>${signed(r.diff)}</b>. ${r.p <= 0.05 ? "This stood out in the first check only." : "This difference did not stand out even in the first check."}</p></div>`;
}
function distribution(r, group) {
  const bins = r.counts[group];
  const peak = bins.indexOf(Math.max(...bins));
  return `<h4>${sample[group]}</h4><div class="ge-tag">12 samples · average ${f(r.means[group])}</div>
 <div class="ge-dots" role="img" aria-label="Samples per signal range. ${bins.map((k, j) => k + " from " + (j + r.start) + " to below " + (j + r.start + 1)).join(". ")}">
 ${bins.map((k, j) => `<div><b>${k}</b>${"<i></i>".repeat(k)}<span>${j + r.start}–${j + r.start + 1}</span></div>`).join("")}</div>
 <small>Signal range · each interval includes its lower end only</small>
 <p>${bins[peak]} of 12 readings were at least ${peak + r.start} and below ${peak + r.start + 1}. The average uses the original values before grouping.</p><small>Source row ${n(r.row)} · probe ${r.probe}</small>`;
}
function gaps(r) {
  const max =
    Math.ceil(
      Math.max(Math.abs(r.men), Math.abs(r.women), Math.abs(r.diff)) * 2,
    ) / 2;
  return `<small>Smoker average minus non-smoker average</small>
 ${[r.men, r.women, r.diff].map((v, i) => `<div class="ge-bar ge-delta"><div><span>${["Men", "Women", "Difference between gaps"][i]}</span><b>${signed(v)}</b></div><div class="ge-track"><i style="left:${50 + Math.min(0, (50 * v) / max)}%;width:${(50 * Math.abs(v)) / max}%"></i></div></div>`).join("")}
 <div class="ge-axis"><span>−${max}</span><span>0</span><span>+${max}</span></div>
 <div class="ge-callout">Women’s gap − men’s gap<b>${f(r.women, 3)} − (${f(r.men, 3)}) ≈ ${signed(r.diff)}</b></div>
 <small>Bars left of zero are negative. Values are rounded for display.</small>`;
}
function inspection(r) {
  return `<div class="ge-callout">Difference ÷ standard error<b>${f(r.diff, 3)} ÷ ${f(r.se, 3)} ≈ ${f(r.diff / r.se)}</b></div>
 <p>For ${r.symbol}, the gap difference is ${f(Math.abs(r.diff / r.se))} standard errors from zero. Its two-sided p-value is <b>${f(r.p, 6)}</b>. ${r.p < 0.05 ? "That is below 0.05, before considering all the other tests." : "That is above 0.05, so this row does not pass the first check."}</p>`;
}
function options(select, items, chosen = 0) {
  select.innerHTML = items
    .map((label, i) => `<option value="${i}">${label}</option>`)
    .join("");
  select.selectedIndex = chosen;
}

export function bindExpression(root, signal, data) {
  const get = (selector) => root.querySelector(selector);
  const control = (id) => get(`[data-control="${id}"]`);
  const show = (id, html) => {
    get(`[data-view="${id}"]`).innerHTML = html;
  };
  const on = (el, event, fn) => el.addEventListener(event, fn, { signal });
  const { examples, audit, results, ranks, bins, coverage } = data;
  show(
    "coverage",
    `<p>I repeated the comparison on the entire file. Only ${coverage.excluded} rows lacked enough variation within groups to estimate uncertainty. Each row uses the same 48 samples.</p>
  ${[
    ["With a gene label", coverage.annotated],
    ["With or without a label", coverage.all],
  ]
    .map(
      ([label, x]) =>
        `<div class="ge-line"><span>${label} · ${n(x.tested)} tested</span><b>${x.raw} flagged → ${x.adjusted} after correction</b></div>`,
    )
    .join("")}
  <p>The first count uses a 5% threshold for each test. The second adjusts for testing many rows together. Neither analysis found a signal that passed this stricter check.</p>
    <details><summary>Which reference lists did the chip cover?</summary><p>Each count shows how many distinct names on a course list appear in the usable rows. One name can appear on several rows.</p>
    ${Object.entries(coverage.lists)
      .map(
        ([label, v]) =>
          `<div class="ge-line"><span>${label}</span><b>${v.present} of ${v.total}</b></div>`,
      )
      .join("")}
    <p>A match here only confirms that a name appears in the table. It says nothing about an effect of smoking.</p></details>`,
  );
  const inputs = ["row", "sample-row", "method-row"].map(control);
  let group = 0;
  const groups = get("[data-groups]");
  groups.innerHTML = sample
    .map(
      (label, i) =>
        `<button type="button" data-sample="${i}">${label}<strong>12 samples</strong></button>`,
    )
    .join("");
  function pickGroup(index) {
    group = index;
    [...groups.children].forEach((el, i) =>
      el.setAttribute("aria-pressed", String(i === group)),
    );
    show("distribution", distribution(examples[+inputs[0].value], group));
  }
  [...groups.children].forEach((el, i) => on(el, "click", () => pickGroup(i)));
  // Keep a single selected gene across the three tabs.
  function pick(index) {
    inputs.forEach((el) => (el.value = String(index)));
    const r = examples[index],
      [a, b, c, d] = r.means;
    show("row", means(r));
    pickGroup(group);
    show(
      "arithmetic",
      `<div class="ge-callout">${r.symbol} · smoker minus non-smoker<b>Men &nbsp; ${f(b, 3)} − ${f(a, 3)} ≈ ${signed(r.men)}</b><b>Women &nbsp; ${f(d, 3)} − ${f(c, 3)} ≈ ${signed(r.women)}</b></div>`,
    );
    show("gaps", gaps(r));
    show("uncertainty", inspection(r));
    show(
      "formula",
      `<p>For each sample, square its distance from its own group mean. Adding these gives ${f(r.se * r.se * 132, 3)}. Estimating four means from 48 observations leaves 44 degrees of freedom.</p>
   <p>Standard error = √[(${f(r.se * r.se * 132, 3)} ÷ 44) × (4 ÷ 12)] ≈ ${f(r.se, 3)}. All four groups contribute, each with 12 samples.</p>
   <p>I compare the signed ratio above with a t distribution with 44 degrees of freedom. Squaring it gives the two-way ANOVA interaction statistic. This assumes independent samples, comparable variance and approximately normal errors within groups.</p>
   <small>Rank ${n(r.rank)} of ${n(data.n)} · adjusted p = ${f(r.q, 6)}</small>`,
    );
  }
  for (const el of inputs) {
    options(
      el,
      examples.map((r) => r.symbol),
    );
    on(el, "change", () => pick(+el.value));
  }
  pick(0);
  show(
    "audit",
    card(
      `<h4>How many rows stayed?</h4>${[
        [audit.rows, "Original measurements"],
        [-audit.excluded.missing_symbol, "Missing gene label"],
        [-audit.excluded.constant, "Identical readings"],
        [data.n, "Measurements tested"],
      ]
        .map(
          ([count, label]) =>
            `<div class="ge-line"><span>${label}</span><b>${n(count)}</b></div>`,
        )
        .join(
          "",
        )}<p>One test per measurement. Several rows may refer to one gene, so this is not a count of distinct genes.</p>`,
    ),
  );
  const hist = get("[data-hist]"),
    slider = control("bin");
  function interval(i) {
    return f(i / 20) + " to " + (i === 19 ? "" : "below ") + f((i + 1) / 20);
  }
  hist.innerHTML = bins
    .map(
      (v, i) =>
        `<button type="button" aria-label="${interval(i)}, ${n(v)} measurements"><i style="height:${(100 * v) / Math.max(...bins)}%"></i></button>`,
    )
    .join("");
  function inspectBin(i) {
    slider.value = String(i + 1);
    [...hist.children].forEach((el, j) =>
      el.setAttribute("aria-pressed", String(i === j)),
    );
    show(
      "bin",
      `<div class="ge-callout">p from ${interval(i)}<b>${n(bins[i])} measurements · ${f((100 * bins[i]) / data.n)}%</b></div>`,
    );
  }
  on(slider, "input", () => inspectBin(+slider.value - 1));
  [...hist.children].forEach((el, i) => on(el, "click", () => inspectBin(i)));
  inspectBin(0);
  const cutoff = control("cutoff"),
    rank = control("rank");
  options(
    cutoff,
    results.map((r) => r.level),
    2,
  );
  options(
    rank,
    ranks.map((r) => n(r.rank)),
  );
  function updateResults() {
    const res = results[+cutoff.value],
      item = ranks[+rank.value];
    const max = Math.ceil(Math.max(...results.map((s) => s.raw)) / 100) * 100;
    show(
      "cutoff",
      `<small>Measurements passing · scale 0 to ${n(max)}</small>
   ${bar("Individual check", res.raw, max, "ge-count")}
   ${bar("After adjustment", res.adjusted, max, "ge-count")}
   <div class="ge-callout"><b>${n(res.raw)} pass the first check</b>That’s ${f((100 * res.raw) / data.n)}% of ${n(data.n)} measurements. ${res.adjusted} pass the second check.</div>
   <small>Both bars start at zero. An empty track means no measurements passed.</small>`,
    );
    const limit = (res.level * item.rank) / data.n;
    show(
      "rank",
      `<small>Row ${n(item.row)} · rank ${n(item.rank)} of ${n(data.n)}</small>
    <div class="ge-callout">Limit = cutoff × rank ÷ tests<b>${res.level} × ${n(item.rank)} ÷ ${n(data.n)}</b></div>
    <div class="ge-line"><span>Allowed p-value</span><b>${f(limit, 9)}</b></div>
    <div class="ge-line"><span>Observed p-value</span><b>${f(item.p, 9)}</b></div>
    <p>The observed value is ${f(item.p / limit, 1)} times the limit. This rank misses the cutoff.</p>`,
    );
  }
  for (const el of [cutoff, rank]) on(el, "change", updateResults);
  updateResults();
}
