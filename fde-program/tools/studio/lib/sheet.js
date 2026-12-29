// A diagram, described once. It becomes a PNG for the lessons and real, editable shapes on a slide.
//
//   s.zone("Private subnet", 0, 0, 6, 3)
//   s.box("db", 1, 1, 3, 1.2, "Database\nPostgreSQL 17", { icon: "Database" })
//   s.arrow("api>db", "SQL")          also: "a<>b" both ways, "a--b" no head, "a.bottom>b.left" fixed sides
//
// One unit is 100 pixels in the picture. A sheet is 15 units wide.
const { C, fonts, iconSvg, iconPng, runs, rich, contours, escape, foot } = require("./brand");

const KINDS = {
  main: { fill: C.green, text: C.white, icon: C.white },
  hot: { fill: C.orange, text: C.ink, icon: C.ink },
  soft: { fill: C.mint, text: C.ink, icon: C.green },
  plain: { fill: C.white, text: C.ink, icon: C.green, line: C.line },
  dark: { fill: C.ink, text: C.white, icon: C.white },
  ghost: { fill: C.white, text: C.slate, icon: C.slate, line: C.slate, dash: true },
  bad: { fill: "FDE9DE", text: C.ink, icon: "C24E0C", line: C.orange },
};
const LINES = { main: C.green, hot: "D9570F", plain: C.slate, dark: C.ink };

class Sheet {
  constructor(ref, title, sub, height = 6) {
    Object.assign(this, { ref, title, sub, height, parts: [], at: {} });
  }
  zone(label, x, y, w, h, kind = "soft") {
    this.parts.push({ is: "zone", x, y, w, h, label, kind });
    return this;
  }
  box(id, x, y, w, h, text, o = {}) {
    this.at[id] = { x, y, w, h };
    this.parts.push({ is: "box", x, y, w, h, text, kind: "plain", size: 24, ...o });
    return this;
  }
  text(x, y, w, text, o = {}) {
    this.parts.push({ is: "text", x, y, w, h: 0.4, text, size: 22, color: C.ink, align: "left", ...o });
    return this;
  }
  icon(name, x, y, size, color = C.green) {
    this.parts.push({ is: "icon", name, x, y, size, color });
    return this;
  }
  num(n, x, y, kind = "hot") {
    this.parts.push({ is: "num", n, x, y, kind });
    return this;
  }
  line(points, o = {}) {
    this.parts.push({ is: "line", points, color: LINES[o.kind || "plain"], width: 3, ...o });
    return this;
  }
  arrow(way, label = "", o = {}) {
    const [, from, how, to] = way.match(/^([\w.]+)\s*(<>|--|>|<)\s*([\w.]+)$/) || [];
    if (!from) throw new Error(`I do not understand the arrow "${way}"`);
    const [a, sideA] = this.end(from), [b, sideB] = this.end(to);
    const points = o.via ? [this.side(a, sideA || this.towards(a, o.via[0]), o.from), ...o.via, this.side(b, sideB || this.towards(b, o.via.at(-1)), o.to)] : route(a, sideA, b, sideB, o, this);
    this.line(points, { kind: "plain", ...o, end: how !== "--" && how !== "<", start: how === "<>" || how === "<" });
    if (label || o.n) {
      const legs = points.slice(1).map((p, i) => [points[i], p]).sort((p, q) => length(q) - length(p));
      const leg = o.leg !== undefined ? [points[o.leg], points[o.leg + 1]] : legs[0];
      const t = o.t ?? 0.5, x = leg[0][0] + (leg[1][0] - leg[0][0]) * t, y = leg[0][1] + (leg[1][1] - leg[0][1]) * t;
      if (label) this.parts.push({ is: "label", x: x + (o.dx || 0), y: y + (o.dy || 0), text: label, w: o.w || 0, size: o.size || 20, n: o.n });
      else this.num(o.n, x, y);
    }
    return this;
  }
  end(name) {
    const [id, side] = name.split(".");
    if (!this.at[id]) throw new Error(`There is no box "${id}" in "${this.title}"`);
    return [this.at[id], side];
  }
  side(b, side, part = 0.5) {                                          // part: where on this side, 0 = left or top, 1 = right or bottom
    return { left: [b.x, b.y + b.h * part], right: [b.x + b.w, b.y + b.h * part], top: [b.x + b.w * part, b.y], bottom: [b.x + b.w * part, b.y + b.h] }[side];
  }
  towards(b, [px, py]) {
    const dx = px - (b.x + b.w / 2), dy = py - (b.y + b.h / 2);
    return Math.abs(dx) / b.w > Math.abs(dy) / b.h ? (dx > 0 ? "right" : "left") : dy > 0 ? "bottom" : "top";
  }
}
const length = ([p, q]) => Math.hypot(p[0] - q[0], p[1] - q[1]);

function route(a, sideA, b, sideB, { shift = 0, from, to }, sheet) {
  const gapX = Math.max(b.x - (a.x + a.w), a.x - (b.x + b.w)), gapY = Math.max(b.y - (a.y + a.h), a.y - (b.y + b.h));
  const fixed = sideA || sideB || from || to, flat = (s) => ["left", "right"].includes(s);
  const across = sideA ? flat(sideA) : sideB && gapX >= 0 ? flat(sideB) || gapY < 0 : gapX >= 0 && (gapY < 0 || gapX >= gapY);
  sideA ||= across ? (b.x > a.x ? "right" : "left") : b.y > a.y ? "bottom" : "top";
  sideB ||= across ? (b.x > a.x ? "left" : "right") : b.y > a.y ? "top" : "bottom";
  const p = sheet.side(a, sideA, from), q = sheet.side(b, sideB, to);
  const flatA = ["left", "right"].includes(sideA), flatB = ["left", "right"].includes(sideB);
  if (flatA && flatB) {                                              // straight where both boxes share a height
    const low = Math.max(a.y, b.y), high = Math.min(a.y + a.h, b.y + b.h);
    if (!fixed && high - low > 0.15) p[1] = q[1] = Math.min(a.h, b.h) > 1.2 && Math.abs(p[1] - q[1]) < 0.01 ? p[1] : Math.min(high - 0.08, Math.max(low + 0.08, a.h < b.h ? p[1] : q[1]));
    p[1] += shift; q[1] += shift;
    if (Math.abs(p[1] - q[1]) < 0.02) return [p, q];
    const mid = (p[0] + q[0]) / 2;
    return [p, [mid, p[1]], [mid, q[1]], q];
  }
  if (!flatA && !flatB) {
    const low = Math.max(a.x, b.x), high = Math.min(a.x + a.w, b.x + b.w);
    if (!fixed && high - low > 0.15) p[0] = q[0] = Math.min(high - 0.08, Math.max(low + 0.08, a.w < b.w ? p[0] : q[0]));
    p[0] += shift; q[0] += shift;
    if (Math.abs(p[0] - q[0]) < 0.02) return [p, q];
    const mid = (p[1] + q[1]) / 2;
    return [p, [p[0], mid], [q[0], mid], q];
  }
  return flatA ? [p, [q[0], p[1]], q] : [p, [p[0], q[1]], q];
}

// Who says what to whom, one after the other
function talk(sheet, who, steps, { top = 0, gap = 0.72, size = 22 } = {}) {
  const width = 15 / who.length, x = {};
  who.forEach(([id, label, icon, kind], i) => {
    x[id] = width * (i + 0.5);
    sheet.box(id, x[id] - Math.min(width - 0.3, 3) / 2, top, Math.min(width - 0.3, 3), 0.85, label, { icon, kind: kind || (i ? "soft" : "main"), size });
  });
  const start = top + 0.85, end = start + 0.35 + steps.length * gap;
  who.forEach(([id]) => sheet.parts.unshift({ is: "line", points: [[x[id], start], [x[id], end]], color: C.line, width: 3, dash: true }));
  steps.forEach(([way, label, kind], i) => {
    const y = start + 0.55 + i * gap;
    if (way.startsWith("=")) return sheet.box(`note${i}`, ...noteAt(way.slice(1).split(","), x, y, width), label, { kind: kind || "hot", size: 20 });
    const [, from, dash, to] = way.match(/^(\w+?)(-?)>(\w+)$/);
    if (from === to) {
      sheet.line([[x[from], y - 0.16], [x[from] + 0.45, y - 0.16], [x[from] + 0.45, y + 0.16], [x[from], y + 0.16]], { kind: kind || "main", end: true });
      return sheet.text(x[from] + 0.6, y - 0.2, width, label, { size: 20 });
    }
    sheet.line([[x[from], y], [x[to], y]], { kind: kind || (dash ? "plain" : "main"), dash: !!dash, end: true });
    const left = Math.min(x[from], x[to]), wide = Math.abs(x[to] - x[from]);
    return sheet.text(left + 0.1, y - 0.36, wide - 0.2, label, { size: 20, align: "center", h: 0.32 });
  });
  sheet.height = Math.max(sheet.height, end + 0.1);
  return sheet;
}
const noteAt = (ids, x, y, width) => {
  const xs = ids.map((id) => x[id]), left = Math.min(...xs), right = Math.max(...xs), wide = Math.max(right - left + 1.6, Math.min(width - 0.3, 3.4));
  return [(left + right) / 2 - wide / 2, y - 0.27, wide, 0.52];
};

// ---------------------------------------------------------------- picture for the lessons
const M = 50, HEAD = 150, U = 100;                                    // edge, room for the title, pixels in one unit
function html(sheet) {
  const W = 1600, H = HEAD + sheet.height * U + 62;
  const px = (v) => `${(v * U).toFixed(1)}px`;
  const place = (p) => `left:${px(p.x)};top:${px(p.y)};width:${px(p.w)};height:${px(p.h)}`;
  let below = "", above = "";
  for (const p of sheet.parts) {
    if (p.is === "zone") {
      const look = { soft: `background:#${C.pale};border:2.5px solid #${C.mint}`, mint: `background:#${C.mint}`, dash: `border:2.5px dashed #${C.slate}`, hot: `background:#FEF3EC;border:2.5px solid #${C.orange}`, white: `background:#fff;border:2.5px solid #${C.line}` }[p.kind];
      below += `<div class="zone" style="${place(p)};${look}">${rich(p.label)}</div>`;
    } else if (p.is === "box") {
      const k = KINDS[p.kind], icon = p.icon ? `<i style="width:${p.top ? 46 : 40}px;height:${p.top ? 46 : 40}px">${iconSvg(p.icon, k.icon)}</i>` : "";
      const [head, ...rest] = p.text.split("\n");
      above += `<div class="box ${p.top ? "top" : ""} ${p.icon ? "" : "alone"}" data-fit="${escape(head)}" style="${place(p)};background:#${k.fill};color:#${k.text};font-size:${p.size}px;${k.line ? `border:2.5px ${k.dash ? "dashed" : "solid"} #${k.line}` : ""};${p.align ? `text-align:${p.align}` : ""}">${icon}<span>${p.even ? rich(head) : `<b>${rich(head)}</b>`}${rest.length ? `<small${p.even ? ' style="font-size:1em"' : ""}>${rich(rest.join("\n"))}</small>` : ""}</span></div>`;
    } else if (p.is === "text") {
      above += `<div class="text" data-wide="${escape(p.text)}" style="left:${px(p.x)};top:${px(p.y)};width:${px(p.w)};font-size:${p.size}px;color:#${p.color};text-align:${p.align};${p.bold ? "font-weight:700" : ""}">${rich(p.text)}</div>`;
    } else if (p.is === "label") {
      above += `<div class="label" style="left:${px(p.x)};top:${px(p.y)};font-size:${p.size}px;${p.w ? `width:${px(p.w)};white-space:normal` : ""}">${p.n ? `<em>${p.n}</em>` : ""}${rich(p.text)}</div>`;
    } else if (p.is === "num") {
      above += `<div class="num" style="left:${px(p.x)};top:${px(p.y)};background:#${KINDS[p.kind].fill};color:#${KINDS[p.kind].text}">${p.n}</div>`;
    } else if (p.is === "icon") above += `<i class="free" style="left:${px(p.x)};top:${px(p.y)};width:${px(p.size)};height:${px(p.size)}">${iconSvg(p.name, p.color)}</i>`;
  }
  const lines = sheet.parts.filter((p) => p.is === "line").map((p) => {
    const d = p.points.map((q) => q.map((v) => (v * U).toFixed(1)).join(" "));
    const head = (from, to) => {
      const a = Math.atan2(to[1] - from[1], to[0] - from[0]), s = 0.17, q = (t) => `${((to[0] - Math.cos(a + t) * s) * U).toFixed(1)} ${((to[1] - Math.sin(a + t) * s) * U).toFixed(1)}`;
      return `<path d="M${to.map((v) => v * U)}L${q(0.45)}L${q(-0.45)}Z" fill="#${p.color}"/>`;
    };
    const cut = (from, to) => { const l = Math.hypot(to[0] - from[0], to[1] - from[1]) || 1; return [to[0] - ((to[0] - from[0]) / l) * 0.1, to[1] - ((to[1] - from[1]) / l) * 0.1]; };
    const pts = p.points.map((q) => [...q]);
    if (p.end) pts[pts.length - 1] = cut(pts.at(-2), pts.at(-1));
    if (p.start) pts[0] = cut(pts[1], pts[0]);
    return `<polyline points="${pts.map((q) => q.map((v) => (v * U).toFixed(1)).join(",")).join(" ")}" fill="none" stroke="#${p.color}" stroke-width="${p.width}" stroke-linejoin="round" ${p.dash ? 'stroke-dasharray="9 8"' : ""}/>${p.end ? head(p.points.at(-2), p.points.at(-1)) : ""}${p.start ? head(p.points[1], p.points[0]) : ""}` + (d ? "" : "");
  }).join("");
  const hills = contours(sheet.title.length + 3, 1490, 40, 7, 46).map((d) => `<path d="${d}"/>`).join("");
  return `<!doctype html><meta charset="utf-8"><style>${fonts}
  *{box-sizing:border-box} body{margin:0;width:${W}px;height:${H}px;background:#fff;color:#${C.ink};font-family:Overpass;position:relative;overflow:hidden}
  h1{position:absolute;left:${M}px;top:34px;margin:0;font:700 38px/1.15 Besley;color:#${C.green}} h2{position:absolute;left:${M}px;top:90px;margin:0;font:400 24px/1.3 Overpass;color:#${C.slate}}
  footer{position:absolute;right:${M}px;bottom:14px;font:600 18px Overpass;color:#${C.slate}} footer b{color:#D9570F;font-weight:800;margin-right:9px;letter-spacing:.05em} main{position:absolute;left:${M}px;top:${HEAD}px;width:1500px;height:${sheet.height * U}px}
  .hills{position:absolute;inset:0;width:${W}px;height:${H}px} .hills path{fill:none;stroke:#${C.mint};stroke-width:2.5}
  main>*{position:absolute} svg.lines{left:0;top:0;width:1500px;height:${sheet.height * U}px;overflow:visible}
  .zone{border-radius:16px;padding:10px 16px;font:700 21px/1.25 Overpass;color:#${C.slate}}
  .box{border-radius:12px;display:flex;align-items:center;gap:13px;padding:6px 15px;line-height:1.22} .box i{flex:none;display:flex} .box span{padding-top:.18em;flex:1} .box small{display:block;font-size:.86em;line-height:1.28;margin-top:1px} .box.top{flex-direction:column;justify-content:center;gap:5px;text-align:center} .box.top span{flex:none} .box.alone{text-align:center}
  .text{line-height:1.28} .label{transform:translate(-50%,-50%);background:#fff;padding:5px 9px 2px;border-radius:7px;line-height:1.2;white-space:nowrap;text-align:center} .label em{display:inline-flex;width:28px;height:28px;margin:-3px 8px 0 -2px;vertical-align:middle;align-items:center;justify-content:center;padding-top:4px;border-radius:50%;background:#${C.orange};font:700 18px Overpass}
  .num{width:36px;height:36px;margin:-18px;border-radius:50%;display:flex;align-items:center;justify-content:center;font:700 21px Overpass;padding-top:4px}
  code{font-family:"Overpass Mono";font-size:.92em} b{font-weight:700}
  </style><svg class="hills">${hills}</svg><h1>${rich(sheet.title)}</h1><h2>${rich(sheet.sub || "")}</h2><main>${below}<svg class="lines">${lines}</svg>${above}</main>${foot(sheet.ref)}`;
}

// ---------------------------------------------------------------- the same on a slide
async function onSlide(sheet, slide, pres, area) {
  const k = Math.min(area.w / 15, area.h / sheet.height), X = area.x + (area.w - 15 * k) / 2, Y = area.y + (area.h - sheet.height * k) / 2;
  const S = pres.SchemeColor, scheme = { [C.green]: S.accent1, [C.orange]: S.accent2, [C.ink]: S.text1, [C.slate]: S.accent3, [C.mint]: S.background2, [C.white]: S.background1 };
  const c = (hex) => scheme[hex] || hex;
  const pt = (size) => Math.round(size * k * 0.72 * 10) / 10 * 1.03;
  const at = (p) => ({ x: X + p.x * k, y: Y + p.y * k, w: p.w * k, h: p.h * k });
  const words = (text, base) => runs(text).map((r) => ({ text: r.text, options: { ...base, bold: r.bold || base.bold, ...(r.code ? { fontFace: "Courier New" } : {}) } }));
  const lines = (p) => {
    for (let i = 1; i < p.points.length; i++) {
      const [a, b] = [p.points[i - 1], p.points[i]], last = i === p.points.length - 1;
      slide.addShape(pres.ShapeType.line, { x: X + Math.min(a[0], b[0]) * k, y: Y + Math.min(a[1], b[1]) * k, w: Math.abs(a[0] - b[0]) * k, h: Math.abs(a[1] - b[1]) * k, flipH: b[0] < a[0], flipV: b[1] < a[1], objectName: "Line",
        line: { color: c(p.color), width: 1.75, dashType: p.dash ? "dash" : "solid", ...(p.end && last ? { endArrowType: "triangle" } : {}), ...(p.start && i === 1 ? { beginArrowType: "triangle" } : {}) } });
    }
  };
  for (const p of sheet.parts.filter((q) => q.is === "zone")) {
    const look = { soft: [C.pale, C.mint], mint: [C.mint, C.mint], dash: [null, C.slate], hot: ["FEF3EC", C.orange], white: [C.white, C.line] }[p.kind];
    slide.addShape(pres.ShapeType.roundRect, { ...at(p), rectRadius: 0.1, fill: look[0] ? { color: c(look[0]) } : { color: S.background1, transparency: 100 }, line: { color: c(look[1]), width: 1.25, dashType: p.kind === "dash" ? "dash" : "solid" }, objectName: "Area" });
    slide.addText(words(p.label, { bold: true }), { x: X + (p.x + 0.12) * k, y: Y + (p.y + 0.06) * k, w: (p.w - 0.2) * k, h: 0.36 * k, margin: 0, fontSize: pt(20), color: c(C.slate), isTextBox: true, valign: "top" });
  }
  sheet.parts.filter((q) => q.is === "line").forEach(lines);
  for (const p of sheet.parts) {
    if (p.is === "box") {
      const look = KINDS[p.kind], [head, ...rest] = p.text.split("\n"), icon = (p.top ? 0.46 : 0.4) * k, pad = 0.14 * k;
      const text = [...words(head, { bold: !p.even, fontSize: pt(p.size), breakLine: false })];
      if (rest.length) { text.at(-1).options.breakLine = true; rest.forEach((l, i) => { const w = words(l, { fontSize: pt(p.size * (p.even ? 1 : 0.86)) }); w.at(-1).options.breakLine = i < rest.length - 1; text.push(...w); }); }
      const margin = p.icon && !p.top ? [(pad * 1.8 + icon) * 72, 5, 2, 2] : p.top && p.icon ? [4, 4, 0, (icon + pad * 0.6) * 72] : [5, 5, 2, 2];      // left, right, bottom, top
      slide.addText(text, { ...at(p), shape: pres.ShapeType.roundRect, rectRadius: 0.08, isTextBox: true, objectName: head.replace(/[*`]/g, "").slice(0, 40), fill: { color: c(look.fill) }, line: look.line ? { color: c(look.line), width: 1.25, dashType: look.dash ? "dash" : "solid" } : { color: c(look.fill), width: 0.5 }, color: c(look.text), align: p.align || (p.icon && !p.top ? "left" : "center"), valign: "middle", margin });
      if (p.icon) {
        const b = at(p);
        slide.addImage({ data: await iconPng(p.icon, look.icon), ...(p.top ? { x: b.x + (b.w - icon) / 2, y: b.y + (b.h - icon - pt(p.size) / 72 * 1.25 * p.text.split("\n").length) / 2 - 0.02 } : { x: b.x + pad, y: b.y + (b.h - icon) / 2 }), w: icon, h: icon, altText: p.icon, objectName: `Icon ${p.icon}` });
      }
    } else if (p.is === "text") slide.addText(words(p.text, { bold: p.bold }), { x: X + p.x * k, y: Y + p.y * k, w: p.w * k, h: Math.max(p.h, 0.32 * p.text.split("\n").length) * k, margin: 0, fontSize: pt(p.size), color: c(p.color), align: p.align, valign: "top", isTextBox: true });
    else if (p.is === "label") {
      const long = Math.max(...p.text.split("\n").map((l) => l.length)), w = p.w || (long * p.size * 0.0051 + (p.n ? 0.4 : 0) + 0.18), h = 0.31 * p.text.split("\n").length;
      slide.addText([...(p.n ? [{ text: `${p.n}  `, options: { bold: true, color: "C24E0C" } }] : []), ...words(p.text, {})], { x: X + (p.x - w / 2) * k, y: Y + (p.y - h / 2) * k, w: w * k, h: h * k, margin: 0, fontSize: pt(p.size), color: S.text1, align: "center", valign: "middle", fill: { color: S.background1 }, isTextBox: true });
    } else if (p.is === "num") slide.addText(String(p.n), { shape: pres.ShapeType.ellipse, x: X + (p.x - 0.18) * k, y: Y + (p.y - 0.18) * k, w: 0.36 * k, h: 0.36 * k, margin: 0, fontSize: pt(20), bold: true, align: "center", valign: "middle", color: c(KINDS[p.kind].text), fill: { color: c(KINDS[p.kind].fill) }, isTextBox: true, objectName: `Step ${p.n}` });
    else if (p.is === "icon") slide.addImage({ data: await iconPng(p.name, p.color), x: X + p.x * k, y: Y + p.y * k, w: p.size * k, h: p.size * k, altText: p.name, objectName: `Icon ${p.name}` });
  }
}

module.exports = { Sheet, talk, html, onSlide };
