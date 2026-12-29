// Charts from real measurements. A PNG for the lessons, a native chart on the slides.
//
//   bars(ref, title, sub, { unit: "ms", rows: [["Round robin", 77137], ["Two choices", 225, "hot"]] })
//   groups(ref, title, sub, { unit: "%", names: ["as it was", "with a cache"], rows: [["Normal day", [54, 100]], ...] })
//   lines(ref, title, sub, { unit: "waiting", x: [0, 10, 20], xName: "minutes", series: [["7 workers", [..]], ...] })
//
// The colours were tested for readers who see red and green badly.
const { C, fonts, escape, rich, contours, foot } = require("./brand");
const COLOURS = ["117A5B", "F26B21", "3F88C5", "B28A00"], GRID = "E2E8E5", QUIET = "A9B8B1";
const nice = (v) => { const p = 10 ** Math.floor(Math.log10(v)), n = v / p; return (n <= 1 ? 1 : n <= 2 ? 2 : n <= 2.5 ? 2.5 : n <= 5 ? 5 : 10) * p; };
const show = (v, unit = "") => { const s = Number.isInteger(v) || Math.abs(v) >= 1000 ? Math.round(v).toLocaleString("en-US") : String(v); return unit.startsWith("$") || unit === "₹" ? unit + s : unit === "%" ? `${s}%` : unit ? `${s} ${unit}` : s; };

class Chart {
  constructor(kind, ref, title, sub, data) {
    Object.assign(this, { kind, ref, title, sub, ...data });
    this.height = data.height || (kind === "lines" ? 6 : Math.max(3.4, this.rows.length * (kind === "groups" ? 0.42 * this.names.length + 0.38 : 0.78) + (kind === "groups" ? 0.7 : 0.3)));
  }
  colour(i) { return this.kind === "bars" ? (this.rows.some((r) => r[2]) ? (this.rows[i][2] === "hot" ? COLOURS[1] : this.rows[i][2] ? COLOURS[0] : QUIET) : COLOURS[0]) : COLOURS[i]; }
}
const legend = (names) => names.map((n, i) => `<span><i style="background:#${COLOURS[i]}"></i>${escape(n)}</span>`).join("");

function picture(chart) {
  const W = 1600, H = 150 + chart.height * 100 + 62, high = chart.height * 100;
  let svg = "", top = "";
  if (chart.kind === "lines") {
    const L = 95, R = chart.right || 300, T = chart.series.length > 1 ? 66 : 30, B = 70, w = 1500 - L - R, h = high - T - B, xs = chart.x, max = chart.max || Math.max(...chart.series.flatMap((s) => s[1].filter((v) => v !== null)));
    const step = nice(max / 4), limit = chart.max || Math.ceil((max * 1.02) / step) * step, X = (v) => L + ((v - xs[0]) / (xs.at(-1) - xs[0])) * w, Y = (v) => T + h - (v / limit) * h;
    for (let v = 0; v <= limit + 1e-9; v += step) svg += `<line x1="${L}" x2="${L + w}" y1="${Y(v)}" y2="${Y(v)}" stroke="#${GRID}" stroke-width="2"/><text x="${L - 14}" y="${Y(v) + 8}" text-anchor="end">${show(Math.round(v * 100) / 100)}</text>`;
    const every = chart.every || Math.ceil(xs.length / 9);
    xs.forEach((v, i) => { if (i % every === 0 || !chart.every && i === xs.length - 1 && i % every > every / 2) svg += `<text x="${X(v)}" y="${T + h + 34}" text-anchor="middle">${chart.xLabels ? escape(chart.xLabels[i]) : show(v)}</text>`; });
    svg += `<text x="${L + w / 2}" y="${high - 4}" text-anchor="middle">${escape(chart.xName || "")}</text>`;
    (chart.marks || []).forEach(([v, name]) => { svg += `<line x1="${L}" x2="${L + w}" y1="${Y(v)}" y2="${Y(v)}" stroke="#${C.slate}" stroke-width="2.5" stroke-dasharray="10 7"/><text x="${L + 12}" y="${Y(v) - 10}" class="strong">${escape(name)}</text>`; });
    const ends = [];
    chart.series.forEach(([name, values], i) => {
      const pts = values.map((v, k) => (v === null ? null : [X(xs[k]), Y(v)])).filter(Boolean), last = pts.at(-1), end = values.filter((v) => v !== null).at(-1);
      svg += `<polyline points="${pts.map((p) => p.map((v) => v.toFixed(1)).join(",")).join(" ")}" fill="none" stroke="#${COLOURS[i]}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/><circle cx="${last[0]}" cy="${last[1]}" r="9" fill="#${COLOURS[i]}" stroke="#fff" stroke-width="4"/>`;
      const peak = Math.max(...values.filter((v) => v !== null)), k = values.indexOf(peak);
      if (Array.isArray(chart.at)) {   // one place per line, null = only in the legend
        const a = chart.at[i];
        if (a !== null) { ends.push({ name, end: values[a], x: X(xs[a]) + 22, y: Y(values[a]) - (values[a] < limit * 0.1 ? 40 : 6) }); svg += `<circle cx="${X(xs[a])}" cy="${Y(values[a])}" r="9" fill="#${COLOURS[i]}" stroke="#fff" stroke-width="4"/>`; }
      } else ends.push(chart.at === "max" ? { name, end: peak, x: X(xs[k]) + 22, y: Y(peak) - 6 } : { name, end, x: last[0] + 18, y: last[1] });
      if (chart.at === "max") svg += `<circle cx="${X(xs[k])}" cy="${Y(peak)}" r="9" fill="#${COLOURS[i]}" stroke="#fff" stroke-width="4"/>`;
    });
    ends.sort((a, b) => a.y - b.y).forEach((e, i) => { if (i && e.y - ends[i - 1].y < 56) e.y = ends[i - 1].y + 56; svg += `<text x="${e.x}" y="${e.y + 1}" class="strong halo">${escape(e.name)}</text><text x="${e.x}" y="${e.y + 27}" class="halo">${escape(show(e.end, chart.unit))}</text>`; });
    if (chart.series.length > 1) top = legend(chart.series.map((s) => s[0]));
  } else {
    const L = (chart.left || 4.2) * 100, room = 1500 - L - 190, all = chart.rows.flatMap((r) => r[1]), max = chart.max || Math.max(...all), many = chart.kind === "groups" ? chart.names.length : 1, thick = many > 1 ? 32 : 36, slot = many > 1 ? 42 * many + 38 : 78, T = many > 1 ? 70 : 24;
    chart.rows.forEach(([name, value], i) => {
      const y0 = T + i * slot;
      svg += `<text x="${L - 20}" y="${y0 + (thick + (many - 1) * 40) / 2 + 9}" text-anchor="end" class="name">${escape(name)}</text>`;
      [].concat(value).forEach((v, k) => {
        const w = Math.max(3, (v / max) * room), y = y0 + k * 40, r = Math.min(6, w / 2);
        svg += `<path d="M${L} ${y}h${w - r}a${r} ${r} 0 0 1 ${r} ${r}v${thick - 2 * r}a${r} ${r} 0 0 1 ${-r} ${r}h${-(w - r)}z" fill="#${chart.colour(many > 1 ? k : i)}"/><text x="${L + w + 14}" y="${y + thick / 2 + 9}" class="strong">${escape(show(v, chart.unit))}</text>`;
      });
    });
    svg += `<line x1="${L}" x2="${L}" y1="${T - 12}" y2="${T + chart.rows.length * slot - (slot - thick - (many - 1) * 40) + 12}" stroke="#${C.slate}" stroke-width="2.5"/>`;
    if (many > 1) top = legend(chart.names);
  }
  const hills = contours(chart.title.length + 3, 1490, 40, 7, 46).map((d) => `<path d="${d}"/>`).join("");
  return `<!doctype html><meta charset="utf-8"><style>${fonts}
  body{margin:0;width:${W}px;height:${H}px;background:#fff;color:#${C.ink};font-family:Overpass;position:relative;overflow:hidden}
  h1{position:absolute;left:50px;top:34px;margin:0;font:700 38px/1.15 Besley;color:#${C.green}} h2{position:absolute;left:50px;top:90px;margin:0;font:400 24px/1.3 Overpass;color:#${C.slate}}
  footer{position:absolute;right:50px;bottom:14px;font:600 18px Overpass;color:#${C.slate}} footer b{color:#D9570F;font-weight:800;margin-right:9px;letter-spacing:.05em} .hills{position:absolute;inset:0;width:${W}px;height:${H}px} .hills path{fill:none;stroke:#${C.mint};stroke-width:2.5}
  main{position:absolute;left:50px;top:150px} main svg{overflow:visible} text{font:400 22px Overpass;fill:#${C.slate}} .halo{paint-order:stroke;stroke:#fff;stroke-width:8px;stroke-linejoin:round} .strong{font-weight:700;fill:#${C.ink}} .name{fill:#${C.ink};font-size:24px}
  .legend{position:absolute;left:0;top:-4px;display:flex;gap:34px;font:600 22px Overpass;z-index:2;background:#fff} .legend span{display:flex;align-items:center;gap:10px;padding-top:3px} .legend i{width:22px;height:22px;border-radius:5px;margin-top:-4px}
  </style><svg class="hills">${hills}</svg><h1>${rich(chart.title)}</h1><h2>${rich(chart.sub || "")}</h2><main><div class="legend">${top}</div><svg width="1500" height="${high}">${svg}</svg></main>${foot(chart.ref)}`;
}

// A real chart in PowerPoint. The person who gives the talk can change the numbers.
function chartOnSlide(chart, slide, pres, area) {
  const S = pres.SchemeColor, font = "+mn-lt", look = { catAxisLabelFontFace: font, valAxisLabelFontFace: font, dataLabelFontFace: font, legendFontFace: font, catAxisLabelFontSize: 14, valAxisLabelFontSize: 12, dataLabelFontSize: 13, legendFontSize: 13, catAxisLabelColor: S.text1, valAxisLabelColor: S.accent3, dataLabelColor: S.text1, legendColor: S.text1, valGridLine: { color: GRID, size: 0.75 }, catGridLine: { style: "none" } };
  const format = chart.unit === "%" ? '#,##0"%"' : chart.unit === "₹" ? '"₹"#,##0' : chart.unit && chart.unit.startsWith("$") ? '"$"#,##0.##' : chart.unit ? `#,##0.## "${chart.unit}"` : "#,##0.##";
  if (chart.kind === "lines") {
    slide.addChart(pres.charts.LINE, chart.series.map(([name, values]) => ({ name, labels: chart.x.map((v, i) => (chart.xLabels ? chart.xLabels[i] : String(v))), values })), { ...area, ...look, chartColors: COLOURS.slice(0, Math.max(2, chart.series.length)), lineSize: 3, lineDataSymbol: "none", showLegend: chart.series.length > 1, legendPos: "t", showCatAxisTitle: !!chart.xName, catAxisTitle: chart.xName, catAxisTitleFontSize: 12, catAxisTitleColor: C.slate, catAxisTitleFontFace: font, showValAxisTitle: !!chart.unit, valAxisTitle: chart.unit, valAxisTitleFontSize: 12, valAxisTitleColor: C.slate, valAxisTitleFontFace: font, valAxisLabelFormatCode: "#,##0.##", catAxisLabelFrequency: Math.ceil(chart.x.length / 10), valAxisLineShow: false, altText: chart.title });
    return;
  }
  const rows = [...chart.rows].reverse(), names = chart.kind === "groups" ? chart.names : [chart.title], order = names.map((_, i) => i).reverse();
  slide.addChart(pres.charts.BAR, (chart.kind === "groups" ? order : [0]).map((k) => ({ name: names[k], labels: rows.map((r) => r[0]), values: rows.map((r) => [].concat(r[1])[k]) })), {
    ...area, ...look, barDir: "bar", barGapWidthPct: chart.kind === "groups" ? 45 : 70, chartColors: chart.kind === "groups" ? order.map((k) => COLOURS[k]) : rows.map((_, i) => chart.colour(chart.rows.length - 1 - i)), showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: format, valAxisHidden: true, valGridLine: { style: "none" }, valAxisLineShow: false, catAxisLineShow: true, showLegend: chart.kind === "groups", legendPos: "t", valAxisMinVal: 0, altText: chart.title });
}
const make = (kind) => (ref, title, sub, data) => new Chart(kind, ref, title, sub, data);
module.exports = { Chart, bars: make("bars"), groups: make("groups"), lines: make("lines"), picture, chartOnSlide, COLOURS };
