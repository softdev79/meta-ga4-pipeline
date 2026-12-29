// Drawings made of simple parts. Every function gives back a piece of SVG.
const { contours } = require("./brand");
const G = "0B5D45", O = "F26B21", INK = "12263A", SL = "5B6B7A", MI = "E3F1EB", PA = "F3F8F6", W = "FFFFFF", G2 = "2F7F66", G3 = "8FC1AE", G4 = "BFDDD1", SUN = "FFD08A", BOX = "D9A066", BOX2 = "C48A50", GREY = "D5DEDA";
const SKIN = ["C98F62", "8D5B3A", "E2AE85", "A9714B", "6F4428"], HAIR = "1E1A22";

const rect = (x, y, w, h, fill, r = 0, more = "") => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="#${fill}" ${more}/>`;
const circ = (x, y, r, fill, more = "") => `<circle cx="${x}" cy="${y}" r="${r}" fill="#${fill}" ${more}/>`;
const path = (d, fill, more = "") => `<path d="${d}" fill="${fill === "none" ? "none" : `#${fill}`}" ${more}/>`;
const line = (points, color, width, more = "") => `<polyline points="${points.map((p) => p.join(",")).join(" ")}" fill="none" stroke="#${color}" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round" ${more}/>`;
const text = (x, y, words, size, color = INK, anchor = "middle", weight = 700, more = "") => `<text x="${x}" y="${y}" font-family="Overpass, Inter, Arial" font-size="${size}" font-weight="${weight}" fill="#${color}" text-anchor="${anchor}" ${more}>${words}</text>`;
const at = (x, y, inside, scale = 1, turn = 0) => `<g transform="translate(${x} ${y}) scale(${Array.isArray(scale) ? scale.join(" ") : scale}) rotate(${turn})">${inside}</g>`;

// Hills like on a map, from outside to inside
function hill(seed, cx, cy, rings, step, colors, stroke, squash = 0.6) {
  return contours(seed, cx, cy, rings, step, squash).reverse().map((d, i) => path(d, colors[Math.min(colors.length - 1, Math.floor((i / rings) * colors.length))], stroke ? `stroke="#${stroke}" stroke-width="2.5"` : "")).join("");
}
function map({ sky = MI, land = true, seed = 5, ground = 640, floor = W, lines = true } = {}) {
  let s = rect(0, 0, 1600, 900, sky);
  if (lines) s += contours(seed, 1250, 250, 12, 62, 0.62).map((d) => path(d, "none", `stroke="#${sky === MI ? W : "1C3A52"}" stroke-width="3" opacity="0.8"`)).join("") + contours(seed + 4, 180, 180, 7, 60, 0.7).map((d) => path(d, "none", `stroke="#${sky === MI ? W : "1C3A52"}" stroke-width="3" opacity="0.8"`)).join("");
  return s + (land ? rect(0, ground, 1600, 900 - ground, floor) : "");
}

// A person. x, y: between the feet. Hands go where you say; the elbows find their place themselves.
function person(x, y, o = {}) {
  const { s = 1, skin = 0, hair = "short", hairColor = HAIR, shirt = G, pants = INK, left = [-58, -165], right = [58, -165], look = 0, glasses, beard, vest, kurta, dress, lanyard, headset, helmet, bag, bust, flip, sash } = o;
  const tone = SKIN[skin];
  const arm = (side, [hx, hy]) => {
    const sx = side * 35, sy = -250, a = 60, b = 58, dx = hx - sx, dy = hy - sy, d = Math.min(a + b - 1, Math.max(20, Math.hypot(dx, dy)));
    const turn = Math.acos(Math.min(1, (a * a + d * d - b * b) / (2 * a * d))), base = Math.atan2(dy, dx), k = d / (Math.hypot(dx, dy) || 1), tx = sx + dx * k, ty = sy + dy * k;
    const elbows = [turn, -turn].map((t) => [sx + a * Math.cos(base + t), sy + a * Math.sin(base + t)]);          // two places are possible
    const score = ([ex, ey]) => side * ex + (hy < -225 ? 2 : 0.4) * ey;                                            // outside and low looks natural
    const [ex, ey] = score(elbows[0]) > score(elbows[1]) ? elbows[0] : elbows[1];
    return line([[sx, sy], [ex, ey]], shirt, 25) + line([[ex, ey], [tx, ty]], o.short ? tone : shirt, o.short ? 18 : 22) + (o.short ? line([[sx, sy], [sx + (ex - sx) * 0.75, sy + (ey - sy) * 0.75]], shirt, 25) : "") + circ(tx + (tx - ex) * 0.1, ty + (ty - ey) * 0.1, 12.5, tone);
  };
  const legs = bust ? "" : dress ? path("M-34 -160 L-50 -18 Q0 -6 50 -18 L34 -160Z", dress) + rect(-34, -14, 30, 13, INK, 6) + rect(5, -14, 30, 13, INK, 6)
    : line([[-17, -150], [-20, -12]], pants, 30) + line([[17, -150], [20, -12]], pants, 30) + path("M-44 0 q0 -17 20 -17 h18 v17z M6 0 v-17 h18 q20 0 20 17z", "2B2F36");
  const long = kurta ? path("M-40 -190 L-46 -92 Q0 -82 46 -92 L40 -190Z", shirt) : "";
  const body = path("M-20 -272 Q-47 -268 -48 -240 L-40 -142 Q0 -132 40 -142 L48 -240 Q47 -268 20 -272Z", shirt) + (vest ? path("M-22 -272 Q-46 -268 -47 -240 L-40 -142 L-9 -138 L-9 -252Z M22 -272 Q46 -268 47 -240 L40 -142 L9 -138 L9 -252Z", O) + rect(-44, -205, 34, 11, SUN) + rect(10, -205, 34, 11, SUN) : "") + (sash ? path("M-46 -244 Q-44 -268 -22 -272 L42 -146 Q20 -136 -2 -136Z", sash) : "") + (lanyard ? line([[-14, -271], [0, -222], [14, -271]], O, 5) + rect(-11, -222, 22, 28, W, 4) + rect(-6, -214, 12, 4, G) : "");
  const f = look * 7, hx = 0, hy = -320;
  const back = { long: path(`M-37 -322 Q-42 -250 -30 -244 L30 -244 Q42 -250 37 -322Z`, hairColor), bun: circ(-look * 26, -354, 17, hairColor), curly: [[-32, -330], [32, -330], [-30, -306], [30, -306], [-36, -318], [36, -318]].map(([a, b]) => circ(a, b, 15, hairColor)).join("") }[hair] || "";
  const top = { bald: "", hijab: "", turban: path("M-37 -326 Q-44 -372 0 -374 Q44 -372 37 -326 Q0 -346 -37 -326Z", o.turban || O) + line([[-34, -334], [4, -364]], "D9570F", 4) + line([[34, -334], [-2, -356]], "D9570F", 4) }[hair];
  const crown = top !== undefined ? top : hair === "curly" ? [[-22, -346], [0, -354], [22, -346], [-32, -334], [32, -334], [-10, -350], [12, -351]].map(([a, b]) => circ(a, b, 14, hairColor)).join("") : path(`M-36 -318 Q-40 -358 0 -358 Q40 -358 36 -318 Q${30 + f} -338 ${8 + f} -338 Q${-14 + f} -336 -24 -330 Q-32 -326 -36 -318Z`, hairColor);
  const cloth = hair === "hijab" ? path("M-41 -318 Q-42 -362 0 -362 Q42 -362 41 -318 Q44 -262 24 -252 Q0 -244 -24 -252 Q-44 -262 -41 -318Z", o.turban || G2) + `<ellipse cx="${f * 0.7}" cy="-316" rx="25" ry="28" fill="#${tone}"/>` : "";
  const face = circ(-11 + f, hy + 1, 3.2, INK) + circ(12 + f, hy + 1, 3.2, INK) + path(`M${-7 + f} ${hy + 14} q8 7 16 0`, "none", `stroke="#${INK}" stroke-width="3" stroke-linecap="round"`) + (glasses ? [-12, 13].map((g) => circ(g + f, hy + 1, 9.5, "none", `stroke="#${INK}" stroke-width="3" style="fill:none"`)).join("") + line([[-3 + f, hy + 1], [4 + f, hy + 1]], INK, 3) : "");
  const head = rect(-11, -292, 22, 30, tone, 8) + `<ellipse cx="${hx}" cy="${hy}" rx="33" ry="36" fill="#${tone}"/>` + (beard ? path(`M-32 -312 Q-30 -278 0 -280 Q30 -278 32 -312 Q20 -302 ${f} -303 Q-20 -302 -32 -312Z`, hairColor) : "");
  const extra = (headset ? path("M-36 -318 Q-36 -362 0 -362 Q36 -362 36 -318", "none", `stroke="#${O}" stroke-width="7"`) + rect(-43, -330, 14, 26, O, 6) + rect(29, -330, 14, 26, O, 6) + line([[-34, -306], [-14 + f, -298]], O, 4) : "") + (helmet ? path("M-40 -330 Q-40 -372 0 -374 Q40 -372 40 -330Z", O) + rect(-48, -335, 96, 10, O, 5) + rect(-7, -376, 14, 42, SUN, 4) : "");
  const sack = bag ? rect(-52, -262, 104, 104, bag, 20) : "";
  const inside = sack + back + legs + long + body + (bag ? line([[-26, -268], [-28, -190]], bag, 9) + line([[26, -268], [28, -190]], bag, 9) : "") + head + cloth + crown + face + extra + arm(-1, left) + arm(1, right);
  return at(x, y, inside, flip ? [-s, s] : s);
}

const parcel = (x, y, w, h, color = BOX, mark) => rect(x, y - h, w, h, color, 4) + rect(x + w * 0.42, y - h, w * 0.16, h, "EBC79A") + (mark ? text(x + w * 0.5, y - h * 0.32, mark, h * 0.36, INK) : rect(x + w * 0.08, y - h * 0.3, w * 0.24, h * 0.16, W, 2));
function shelf(x, y, w, rows, seed = 1, rowHeight = 92) {
  let s = "", r = seed * 97; const next = () => (r = (r * 16807 + 11) % 2147483647) / 2147483647, h = rows * rowHeight;
  s += rect(x, y - h - 12, 12, h + 12, SL, 3) + rect(x + w - 12, y - h - 12, 12, h + 12, SL, 3);
  for (let i = 0; i < rows; i++) {
    const base = y - i * rowHeight - 8;
    s += rect(x, base, w, 10, SL, 2);
    for (let px = x + 20; px < x + w - 60;) { const pw = 40 + next() * 48, ph = 34 + next() * 34; if (px + pw > x + w - 16) break; if (next() > 0.12) s += parcel(px, base, pw, ph, [BOX, BOX2, G3, BOX, "E8BE8C"][Math.floor(next() * 5)]); px += pw + 6; }
  }
  return s;
}
function rack(x, y, w = 120, units = 7, { dark = INK, lights = [G3, O, G3] } = {}) {
  let s = rect(x, y - units * 34 - 20, w, units * 34 + 20, dark, 8);
  for (let i = 0; i < units; i++) s += rect(x + 10, y - (i + 1) * 34 - 4, w - 20, 26, "223A50", 4) + lights.map((c, k) => circ(x + 24 + k * 14, y - (i + 1) * 34 + 9, 4, (i * 3 + k * 5 + units) % 7 === 0 ? O : c === O ? G3 : c)).join("") + rect(x + w - 50, y - (i + 1) * 34 + 6, 30, 5, SL, 2);
  return s;
}
function screen(x, y, w, h, kind = "chart", frame = INK) {
  let s = rect(x, y, w, h, frame, 12) + rect(x + 9, y + 9, w - 18, h - 18, W, 6);
  const X = x + 26, Y = y + 26, IW = w - 52, IH = h - 52;
  if (kind === "chart") s += [0.35, 0.55, 0.45, 0.7, 0.6, 0.95].map((v, i) => rect(X + i * (IW / 6), Y + IH * (1 - v), IW / 6 - 12, IH * v, i === 5 ? O : G2, 3)).join("");
  if (kind === "list") for (let i = 0; i < Math.floor(IH / 26); i++) s += circ(X + 7, Y + 10 + i * 26, 6, i === 1 ? O : G2) + rect(X + 24, Y + 5 + i * 26, IW * [0.7, 0.5, 0.62, 0.42, 0.66][i % 5], 9, i === 1 ? SUN : GREY, 4);
  if (kind === "code") for (let i = 0; i < Math.floor(IH / 22); i++) s += rect(X + [0, 20, 20, 40, 20, 0][i % 6], Y + 4 + i * 22, IW * [0.4, 0.6, 0.35, 0.45, 0.25, 0.5][i % 6], 9, [G2, GREY, O, GREY, G3, GREY][i % 6], 4);
  if (kind === "board") s += [0, 1, 2].map((i) => rect(X + i * (IW / 3), Y, IW / 3 - 12, IH * 0.3, i === 1 ? "FDE3D2" : MI, 6) + rect(X + i * (IW / 3) + 12, Y + IH * 0.09, IW / 3 * 0.42, IH * 0.12, i === 1 ? O : G, 4)).join("") + path(`M${X} ${Y + IH * 0.86} L${X + IW * 0.18} ${Y + IH * 0.7} L${X + IW * 0.36} ${Y + IH * 0.78} L${X + IW * 0.54} ${Y + IH * 0.52} L${X + IW * 0.7} ${Y + IH * 0.6} L${X + IW * 0.97} ${Y + IH * 0.4}`, "none", `stroke="#${G}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"`) + circ(X + IW * 0.97, Y + IH * 0.4, 9, O);
  return s;
}
const monitor = (x, y, w, h, kind) => rect(x + w / 2 - 12, y - 46, 24, 46, SL) + rect(x + w / 2 - 50, y - 8, 100, 9, SL, 4) + screen(x, y - 40 - h, w, h, kind);
const laptop = (x, y, w = 150, kind = "code") => screen(x, y - w * 0.66, w, w * 0.62, kind) + path(`M${x - 18} ${y} L${x + 4} ${y - 9} L${x + w - 4} ${y - 9} L${x + w + 18} ${y}Z`, SL);
const desk = (x, y, w, h = 150, color = BOX2) => rect(x, y - h, w, 18, color, 5) + rect(x + 22, y - h + 18, 16, h - 18, SL) + rect(x + w - 38, y - h + 18, 16, h - 18, SL);
function truck(x, y, s = 1, color = G, words = "MERIDIAN") {
  return at(x, y, rect(0, -150, 260, 120, color, 8) + text(130, -78, words, 34, W) + path("M268 -110 h62 q14 0 20 14 l24 44 v22 h-106z", O) + path("M284 -98 h42 q8 0 12 8 l16 30 h-70z", "CFE6EE") + rect(-4, -34, 384, 12, INK, 4) + [58, 306].map((c) => circ(c, -20, 30, "2B2F36") + circ(c, -20, 13, GREY)).join(""), s);
}
const tree = (x, y, s = 1, color = G2) => at(x, y, rect(-7, -60, 14, 60, BOX2) + `<ellipse cx="0" cy="-105" rx="46" ry="62" fill="#${color}"/>` + line([[0, -60], [0, -128]], G, 5) + line([[0, -92], [18, -112]], G, 5) + line([[0, -80], [-16, -98]], G, 5), s);
const cloud = (x, y, s = 1, color = W, more = "") => at(x, y, `<path d="M-90 30 Q-126 26 -120 -8 Q-112 -38 -78 -32 Q-64 -78 -14 -72 Q24 -68 34 -38 Q74 -52 96 -22 Q112 22 74 30Z" fill="#${color}" ${more}/>`, s);
const flag = (x, y, h = 150, color = O) => rect(x - 4, y - h, 8, h, INK, 3) + path(`M${x + 4} ${y - h + 4} q34 -16 64 2 q26 14 50 2 v52 q-26 12 -52 -2 q-30 -16 -62 -2z`, color);
const lock = (x, y, s = 1, color = O) => at(x, y, path("M-34 -40 V-74 Q-34 -112 0 -112 Q34 -112 34 -74 V-40", "none", `stroke="#${SL}" stroke-width="16"`) + rect(-52, -50, 104, 84, color, 14) + circ(0, -16, 12, INK) + rect(-5, -14, 10, 28, INK, 4), s);
function robot(x, y, { s = 1, color = G2, left = [-86, -110], right = [86, -110], eyes = W } = {}) {
  const arm = (side, [hx, hy]) => { const sx = side * 52, sy = -168; return line([[sx, sy], [(sx + hx) / 2 + side * 14, (sy + hy) / 2 + 16], [hx, hy]], SL, 15) + circ(hx, hy, 14, INK); };
  return at(x, y, line([[-24, -76], [-24, -14]], SL, 17) + line([[24, -76], [24, -14]], SL, 17) + rect(-44, -18, 38, 18, INK, 8) + rect(6, -18, 38, 18, INK, 8) + rect(-54, -196, 108, 124, color, 24) + rect(-32, -166, 64, 42, MI, 8) + circ(-14, -145, 6, O) + circ(8, -145, 6, G) + rect(-10, -212, 20, 20, SL) + rect(-50, -286, 100, 78, color, 26) + rect(-37, -270, 74, 44, INK, 18) + circ(-16, -248, 8, eyes) + circ(16, -248, 8, eyes) + rect(-3, -312, 6, 28, SL) + circ(0, -316, 9, O) + arm(-1, left) + arm(1, right), s);
}
const bubble = (x, y, w, h, inside, color = W, tail = 0.3) => path(`M${x + 18} ${y} H${x + w - 18} Q${x + w} ${y} ${x + w} ${y + 18} V${y + h - 18} Q${x + w} ${y + h} ${x + w - 18} ${y + h} H${x + w * tail + 34} L${x + w * tail} ${y + h + 30} L${x + w * tail + 4} ${y + h} H${x + 18} Q${x} ${y + h} ${x} ${y + h - 18} V${y + 18} Q${x} ${y} ${x + 18} ${y}Z`, color) + inside;
const paper = (x, y, w = 60, h = 78, rows = 4, turn = 0, color = W) => at(x, y, rect(0, 0, w, h, color, 5, `stroke="#${G4}" stroke-width="2.5"`) + Array.from({ length: rows }, (_, i) => rect(9, 13 + i * 15, (w - 18) * [1, 0.7, 0.9, 0.5][i % 4], 6, i ? GREY : G2, 3)).join(""), 1, turn);
const scene = (...parts) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" width="1600" height="900">${parts.join("")}</svg>`;

module.exports = { G, O, INK, SL, MI, PA, W, G2, G3, G4, SUN, BOX, BOX2, GREY, SKIN, HAIR, rect, circ, path, line, text, at, hill, map, person, parcel, shelf, rack, screen, monitor, laptop, desk, truck, tree, cloud, flag, lock, robot, bubble, paper, scene, contours };
