// A small language for slides. Real text, real shapes, real charts: everything can be changed in PowerPoint.
const fs = require("fs");
const path = require("path");
const JSZip = require("jszip");
const pptxgen = require("pptxgenjs");
const { ROOT, C, folder, iconPng, contours, runs, sharp } = require("./brand");
const { onSlide } = require("./sheet");
const { chartOnSlide } = require("./chart");

const THEME = { name: "Survey", headFontFace: "Cambria", bodyFontFace: "Calibri", colors: { dk1: C.ink, lt1: C.white, dk2: C.green, lt2: C.mint, accent1: C.green, accent2: C.orange, accent3: C.slate, accent4: "3F88C5", accent5: "8FC1AE", accent6: "B28A00", hlink: "0A6B8A", folHlink: C.slate } };
const W = 13.333, X = 0.6, WIDE = 12.13, TOP = 1.5, LOW = 6.75;

async function hills(seed, color, width, height, cx, cy, back) {
  const d = contours(seed, cx, cy, 12, 62, 0.75).map((p) => `<path d="${p}"/>`).join("");
  return "image/png;base64," + (await sharp(Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}"><g fill="none" stroke="#${color}" stroke-width="3">${d}</g></svg>`)).flatten({ background: `#${back}` }).png({ compressionLevel: 9 }).toBuffer()).toString("base64");
}
const linesOf = (text, width, size) => [].concat(text).reduce((n, t) => n + Math.ceil((t.length * size * 0.0068) / width), 0);      // how many lines will a text need?

class Deck {
  constructor(nr, { mark, title }) {
    const pres = (this.pres = new pptxgen());
    pres.layout = "LAYOUT_WIDE"; pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
    pres.title = `${mark} ${title}`; pres.author = "FDE Program"; pres.subject = "Slides for self-study and teaching";
    Object.assign(this, { nr, mark, title, S: pres.SchemeColor, problems: [], count: 0, section: null });
  }
  async frames() {
    const { S, pres, mark, title } = this, light = await hills(4, C.mint, 1000, 340, 800, 60, C.white), dark = await hills(9, "17694F", 1600, 900, 1250, 300, C.green), panel = await hills(6, "17694F", 720, 1000, 560, 880, C.green);
    const foot = (color) => [{ text: { text: mark, options: { x: X, y: 7.02, w: 0.7, h: 0.28, margin: 0, fontSize: 11, bold: true, color: S.accent2, isTextBox: true } } }, { text: { text: title.replace(/&/g, "&amp;"), options: { x: X + 0.62, y: 7.02, w: 8, h: 0.28, margin: 0, fontSize: 11, color, isTextBox: true } } }];
    const number = (color) => ({ x: 12.13, y: 7.06, w: 0.6, h: 0.28, margin: 0, fontSize: 11, color, align: "right" });
    const head = { placeholder: { options: { name: "title", type: "title", x: X, y: 0.42, w: WIDE, h: 0.85, margin: 0, fontSize: 36, bold: true, color: S.accent1, align: "left", valign: "middle" }, text: "Title" } };
    pres.defineSlideMaster({ title: "COVER", background: { color: S.accent1 }, objects: [{ image: { x: 0, y: 0, w: 5.4, h: 7.5, data: panel } }, { placeholder: { options: { name: "title", type: "title", x: X, y: 1.5, w: 4.55, h: 3.2, margin: 0, fontSize: 38, bold: true, color: S.background1, align: "left", valign: "bottom" }, text: "Title" } }, { placeholder: { options: { name: "body", type: "body", x: X, y: 4.95, w: 4.3, h: 1.6, margin: 0, fontSize: 18, color: S.background2, align: "left", valign: "top" }, text: "Text" } }] });
    pres.defineSlideMaster({ title: "PAGE", background: { color: S.background1 }, objects: [{ image: { x: 9.0, y: 0, w: 4.333, h: 1.473, data: light } }, head, ...foot(S.accent3)], slideNumber: number(S.accent3) });
    pres.defineSlideMaster({ title: "DARK", background: { color: S.accent1 }, objects: [{ image: { x: 0, y: 0, w: W, h: 7.5, data: dark } }, { placeholder: { options: { ...head.placeholder.options, color: S.background1 }, text: "Title" } }, ...foot(S.background2)], slideNumber: number(S.background2) });
  }
  slide(layout, title, notes) {
    if (!this.section) this.part("Start");
    const s = this.pres.addSlide({ masterName: layout, sectionTitle: this.section });
    this.count++;
    if (title) s.addText(title, { placeholder: "title" });
    if (title && layout !== "COVER" && title.length > 54) this.problems.push(`slide ${this.count}: the title "${title}" is long (${title.length} letters)`);
    if (!notes) this.problems.push(`slide ${this.count} "${title}" has no notes for the speaker`);
    s.addNotes(notes || "");
    return s;
  }
  part(name) { this.section = name; this.pres.addSection({ title: name }); return this; }
  words(text, base = {}) {
    const out = [];
    [].concat(text).forEach((line, i, all) => { const r = runs(line).map((t) => ({ text: t.text, options: { ...base, ...(t.bold ? { bold: true } : {}), ...(t.code ? { fontFace: "Courier New" } : {}) } })); if (i < all.length - 1) r.at(-1).options.breakLine = true; out.push(...r); });
    return out;
  }
  async disc(s, icon, x, y, size = 0.62, back = "accent1", front = C.white) {
    s.addShape(this.pres.ShapeType.ellipse, { x, y, w: size, h: size, fill: { color: this.S[back] }, line: { color: this.S[back], width: 0.5 }, objectName: `Disc ${icon}` });
    s.addImage({ data: await iconPng(icon, front), x: x + size * 0.22, y: y + size * 0.22, w: size * 0.56, h: size * 0.56, altText: icon, objectName: `Icon ${icon}` });
  }
  picture(name) { const f = path.join(ROOT, folder(this.nr), "images", name); if (!fs.existsSync(f)) throw new Error(`The picture ${name} is missing`); return f; }

  // ------------------------------------------------------------ the kinds of slides
  async cover(title, sub, notes, scene = "cover.jpg") {
    const s = this.slide("COVER", title, notes);
    s.addText(sub, { placeholder: "body" });
    s.addText(this.mark, { x: X, y: 0.6, w: 3, h: 0.45, margin: 0, fontSize: 20, bold: true, color: this.S.accent2, isTextBox: true });
    const cut = await sharp(this.picture(scene)).resize(1600, 1512, { fit: "cover", position: "centre" }).jpeg({ quality: 82 }).toBuffer();
    s.addImage({ data: "image/jpeg;base64," + cut.toString("base64"), x: 5.4, y: 0, w: 7.933, h: 7.5, altText: `Illustration: ${title}`, objectName: "Illustration" });
  }
  // A person from the story says something, on the right are the facts
  async story(title, { who, role, icon = "User", quote, facts, picture }, notes) {
    const s = this.slide("PAGE", title, notes), { S, pres } = this;
    s.addText(this.words(`“${quote}”`), { x: X, y: 1.65, w: 5.9, h: 3.5, shape: pres.ShapeType.roundRect, rectRadius: 0.12, fill: { color: S.background2 }, line: { color: S.background2, width: 0.5 }, margin: [20, 20, 10, 10], fontSize: 24, fontFace: THEME.headFontFace, italic: true, color: S.text1, align: "left", valign: "middle", isTextBox: true, objectName: "Quote" });
    s.addShape(pres.ShapeType.rtTriangle, { x: X + 0.75, y: 5.13, w: 0.42, h: 0.36, flipV: true, fill: { color: S.background2 }, line: { color: S.background2, width: 0.5 }, objectName: "Tail" });
    await this.disc(s, icon, X, 5.65, 0.8);
    s.addText([{ text: who, options: { bold: true, fontSize: 18, breakLine: true } }, { text: role, options: { fontSize: 14, color: S.accent3 } }], { x: X + 1, y: 5.65, w: 4.9, h: 0.8, margin: 0, color: S.text1, valign: "middle", isTextBox: true });
    if (picture) return s.addImage({ data: "image/jpeg;base64," + (await sharp(this.picture(picture)).resize(1200, 988, { fit: "cover" }).jpeg({ quality: 82 }).toBuffer()).toString("base64"), x: 6.9, y: 1.65, w: 5.83, h: 4.8, rounding: false, altText: title, objectName: "Illustration" });
    const h = 4.8 / facts.length;
    for (const [i, [ic, head, text]] of facts.entries()) {
      const y = 1.65 + i * h;
      await this.disc(s, ic, 7.0, y + 0.08, 0.62, i === facts.length - 1 ? "accent2" : "accent1", i === facts.length - 1 ? C.ink : C.white);
      s.addText([{ text: head, options: { bold: true, fontSize: 18, breakLine: true } }, ...this.words(text, { fontSize: 15 })], { x: 7.85, y, w: 4.88, h: h - 0.12, margin: 0, color: S.text1, valign: "top", isTextBox: true, objectName: head });
    }
  }
  /** A screenshot or photo on the left, up to three short remarks on the right. */
  async photo(title, name, say, notes) {
    const s = this.slide("PAGE", title, notes), { S } = this;
    const image = await sharp(this.picture(name)).resize(1700).jpeg({ quality: 84 }).toBuffer();
    const { width, height } = await sharp(image).metadata();
    const w = Math.min(8.3, (4.95 * width) / height), h = (w * height) / width;
    s.addImage({ data: "image/jpeg;base64," + image.toString("base64"), x: X, y: 1.65, w, h, altText: title, objectName: "Photo" });
    for (const [i, [icon, head, text]] of say.entries()) {
      const y = 1.75 + i * 1.6, x = X + w + 0.35;
      await this.disc(s, icon, x, y, 0.56);
      s.addText([{ text: head, options: { bold: true, fontSize: 17, breakLine: true } }, ...this.words(text, { fontSize: 14 })], { x: x + 0.72, y: y - 0.05, w: 12.73 - x - 0.72, h: 1.4, margin: 0, color: S.text1, valign: "top", isTextBox: true, objectName: `Remark ${i + 1}` });
    }
  }
  async diagram(sheet, notes, { title = sheet.title, say } = {}) {
    const s = this.slide("PAGE", title, notes);
    if (say || sheet.sub) s.addText(this.words(say || sheet.sub), { x: X, y: 1.22, w: WIDE, h: 0.36, margin: 0, fontSize: 16, color: this.S.accent3, isTextBox: true, objectName: "Subtitle" });
    await onSlide(sheet, s, this.pres, { x: X, y: 1.72, w: WIDE, h: 5.15 });
  }
  async chart(chart, say, notes, { title = chart.title } = {}) {
    const s = this.slide("PAGE", title, notes);
    if (chart.sub) s.addText(this.words(chart.sub), { x: X, y: 1.22, w: WIDE, h: 0.36, margin: 0, fontSize: 16, color: this.S.accent3, isTextBox: true, objectName: "Subtitle" });
    chartOnSlide(chart, s, this.pres, { x: 0.45, y: 1.75, w: 7.9, h: 5.0 });
    const h = Math.min(1.75, 4.9 / say.length);
    for (const [i, [icon, head, text]] of say.entries()) {
      const y = 1.95 + i * h;
      await this.disc(s, icon, 8.7, y, 0.56, i ? "accent1" : "accent2", i ? C.white : C.ink);
      s.addText([{ text: head, options: { bold: true, fontSize: 17, breakLine: true } }, ...this.words(text, { fontSize: 14 })], { x: 9.45, y: y - 0.04, w: 3.3, h: h - 0.1, margin: 0, color: this.S.text1, valign: "top", isTextBox: true, objectName: head });
    }
  }
  // [icon, head, text] in two or three columns
  async cards(title, items, notes, { columns = items.length === 4 ? 2 : 3, hot = -1 } = {}) {
    const s = this.slide("PAGE", title, notes), rows = Math.ceil(items.length / columns), gap = 0.3, w = (WIDE - gap * (columns - 1)) / columns, room = (LOW - TOP - 0.1 - gap * (rows - 1)) / rows, size = rows > 2 ? 14 : 16;
    if (rows === 1) return this.pillars(s, title, items, w, gap, hot);
    const need = Math.max(...items.map(([, , t]) => 1.2 + linesOf(t, w - (columns === 2 ? 1.3 : 0.5), size) * size * 0.0172)), h = Math.min(room, Math.max(1.5, need + 0.12)), y0 = TOP + 0.1 + Math.min(0.5, (room - h) * rows * 0.25);
    if (need > room) this.problems.push(`slide ${this.count} "${title}": too much text in a card`);
    for (const [i, [icon, head, text]] of items.entries()) {
      const x = X + (i % columns) * (w + gap), y = y0 + Math.floor(i / columns) * (h + gap), side = columns === 2;
      s.addShape(this.pres.ShapeType.roundRect, { x, y, w, h, rectRadius: 0.1, fill: { color: this.S.background2 }, line: { color: this.S.background2, width: 0.5 }, objectName: `Card ${i + 1}` });
      await this.disc(s, icon, x + 0.25, y + 0.25, 0.62, i === hot ? "accent2" : "accent1", i === hot ? C.ink : C.white);
      s.addText(this.words(head), { x: x + 1.05, y: y + 0.25, w: w - 1.25, h: 0.62, margin: 0, fontSize: 18, bold: true, color: this.S.text1, valign: "middle", isTextBox: true, objectName: head });
      s.addText(this.words(text), { x: x + (side ? 1.05 : 0.25), y: y + 0.98, w: w - (side ? 1.3 : 0.5), h: h - 1.08, margin: 0, fontSize: size, color: this.S.text1, valign: "top", isTextBox: true, objectName: `Text ${i + 1}` });
    }
  }
  async compare(title, left, right, notes) {
    const s = this.slide("PAGE", title, notes), w = (WIDE - 0.4) / 2, need = (size) => Math.max(...[left, right].map((o) => o.items.reduce((sum, t) => sum + linesOf(t, w - 0.95, size) * size * 0.0172 + 0.13, 0)));
    const size = [20, 18, 16].find((v) => need(v) < 3.7) || 15, tall = Math.min(5.1, Math.max(3.4, need(size) + 1.6));
    if (need(size) > 3.8) this.problems.push(`slide ${this.count} "${title}": too much text to compare`);
    for (const [i, side] of [left, right].entries()) {
      const x = X + i * (w + 0.4), good = side.good ?? i === 1;
      s.addShape(this.pres.ShapeType.roundRect, { x, y: 1.6, w, h: tall, rectRadius: 0.1, fill: { color: good ? this.S.background2 : "FDE9DE" }, line: { color: good ? this.S.background2 : "FDE9DE", width: 0.5 }, objectName: side.head });
      await this.disc(s, side.icon, x + 0.3, 1.85, 0.7, good ? "accent1" : "accent2", good ? C.white : C.ink);
      s.addText(this.words(side.head), { x: x + 1.2, y: 1.85, w: w - 1.4, h: 0.7, margin: 0, fontSize: 21, bold: true, color: this.S.text1, valign: "middle", isTextBox: true, objectName: side.head });
      const list = side.items.flatMap((t, k) => { const r = this.words(t); r[0].options.bullet = { indent: 14 }; r.at(-1).options.breakLine = k < side.items.length - 1; r.forEach((q) => { q.options.paraSpaceAfter = 9; }); return r; });
      s.addText(list, { x: x + 0.35, y: 2.75, w: w - 0.65, h: tall - 1.25, margin: 0, fontSize: size, color: this.S.text1, valign: "top", isTextBox: true, objectName: `${side.head} list` });
    }
  }
  // Lines that begin with ">>" get a light, [number, head, text] explains
  async code(title, code, say, notes, { size = 14, file, result } = {}) {
    const s = this.slide("PAGE", title, notes), lines = code.replace(/^\n|\n\s*$/g, "").split("\n"), w = say.length ? 7.6 : WIDE, high = Math.min(5.1, Math.max(2.6, lines.length * size * 0.0172 + 0.55 + (file ? 0.3 : 0)));
    const longest = Math.max(...lines.map((l) => l.replace(/^>>/, "").length)), room = Math.floor(((w - 0.5) * 72) / (size * 0.6));
    if (longest > room) this.problems.push(`slide ${this.count} "${title}": a code line has ${longest} letters, there is room for ${room}`);
    if (lines.length * size * 0.0172 + 0.4 > 5.1) this.problems.push(`slide ${this.count} "${title}": too many lines of code`);
    const text = lines.flatMap((raw, i) => {
      const hot = raw.startsWith(">>"), l = hot ? raw.slice(2) : raw, cut = l.search(/(^|\s)(#|--|\/\/)\s/), end = i < lines.length - 1;
      const base = { fontFace: "Courier New", fontSize: size, color: hot ? "FFD08A" : this.S.background1, bold: hot };
      return cut >= 0 ? [{ text: l.slice(0, cut) || " ", options: { ...base } }, { text: l.slice(cut), options: { ...base, bold: false, color: this.S.accent5, breakLine: end } }].filter((r) => r.text !== " " || cut) : [{ text: l || " ", options: { ...base, breakLine: end } }];
    });
    s.addText([...(file ? [{ text: file, options: { fontFace: "Courier New", fontSize: 11, color: this.S.accent5, breakLine: true } }, { text: " ", options: { fontSize: 6, breakLine: true } }] : []), ...text], { x: X, y: 1.6, w, h: high, shape: this.pres.ShapeType.roundRect, rectRadius: 0.1, fill: { color: this.S.text1 }, line: { color: this.S.text1, width: 0.5 }, margin: [18, 14, 10, 10], align: "left", valign: "middle", isTextBox: true, objectName: "Code" });
    if (result) {                                                                                                      // what the computer answers
      const out = result.replace(/^\n|\n\s*$/g, "").split("\n"), y = 1.6 + high + 0.25, tall = out.length * 13 * 0.0172 + 0.4;
      if (y + tall > 6.85) this.problems.push(`slide ${this.count} "${title}": the output runs out of the slide`);
      if (Math.max(...out.map((l) => l.length)) > Math.floor(((w - 0.5) * 72) / 7.8)) this.problems.push(`slide ${this.count} "${title}": an output line is too long`);
      s.addText(out.map((l, i) => ({ text: l || " ", options: { breakLine: i < out.length - 1 } })), { x: X, y, w, h: tall, shape: this.pres.ShapeType.roundRect, rectRadius: 0.1, fill: { color: this.S.background2 }, line: { color: this.S.background2, width: 0.5 }, margin: [18, 14, 6, 6], fontFace: "Courier New", fontSize: 13, color: this.S.text1, align: "left", valign: "middle", isTextBox: true, objectName: "Output" });
    }
    const h = Math.min(1.7, 5.0 / Math.max(1, say.length));
    for (const [i, [icon, head, words]] of say.entries()) {
      await this.disc(s, icon, 8.6, 1.65 + i * h, 0.56);
      s.addText([{ text: head, options: { bold: true, fontSize: 17, breakLine: true } }, ...this.words(words, { fontSize: 14 })], { x: 9.35, y: 1.61 + i * h, w: 3.4, h: h - 0.1, margin: 0, color: this.S.text1, valign: "top", isTextBox: true, objectName: head });
    }
  }
  // Stations of a walk, from left to right
  /** One row of cards: large, with the icon on top, so the slide is not half empty. */
  async pillars(s, title, items, w, gap, hot) {
    const need = (size) => Math.max(...items.map(([, head, t]) => 1.55 + linesOf(head, w - 0.7, 22) * 0.38 + linesOf(t, w - 0.7, size) * size * 0.0172));
    const size = [20, 18, 16].find((v) => need(v) < 4.3) || 15, h = Math.min(4.7, Math.max(3.7, need(size) + 0.5));
    if (need(size) > 4.5) this.problems.push(`slide ${this.count} "${title}": too much text in a card`);
    for (const [i, [icon, head, text]] of items.entries()) {
      const x = X + i * (w + gap), y = 1.75, top = linesOf(head, w - 0.7, 22) * 0.38;
      s.addShape(this.pres.ShapeType.roundRect, { x, y, w, h, rectRadius: 0.1, fill: { color: this.S.background2 }, line: { color: this.S.background2, width: 0.5 }, objectName: `Card ${i + 1}` });
      await this.disc(s, icon, x + 0.35, y + 0.35, 0.85, i === hot ? "accent2" : "accent1", i === hot ? C.ink : C.white);
      s.addText(this.words(head), { x: x + 0.35, y: y + 1.42, w: w - 0.6, h: top, margin: 0, fontSize: 22, bold: true, color: this.S.text1, valign: "top", isTextBox: true, objectName: head });
      s.addText(this.words(text), { x: x + 0.35, y: y + 1.55 + top, w: w - 0.65, h: h - 1.75 - top, margin: 0, fontSize: size, color: this.S.text1, valign: "top", isTextBox: true, objectName: `Text ${i + 1}` });
    }
  }
  async steps(title, items, notes, { sub } = {}) {
    const s = this.slide("PAGE", title, notes), n = items.length, w = WIDE / n, y = 2.2, up = (i) => (i % 2 ? 0.0 : 0.5);
    if (sub) s.addText(this.words(sub), { x: X, y: 1.22, w: WIDE, h: 0.36, margin: 0, fontSize: 16, color: this.S.accent3, isTextBox: true, objectName: "Subtitle" });
    for (let i = 1; i < n; i++) { const a = up(i - 1), b = up(i); s.addShape(this.pres.ShapeType.line, { x: X + (i - 0.5) * w, y: y + 0.45 + Math.min(a, b), w, h: Math.abs(a - b), flipV: b < a, line: { color: this.S.accent2, width: 3, dashType: "sysDot" }, objectName: "Trail" }); }
    for (const [i, [icon, head, text]] of items.entries()) {
      const x = X + i * w, cy = y + up(i);
      await this.disc(s, icon, x + w / 2 - 0.45, cy, 0.9, i === n - 1 ? "accent2" : "accent1", i === n - 1 ? C.ink : C.white);
      s.addText([{ text: `${i + 1}  `, options: { color: "C24E0C" } }, ...this.words(head)], { x: x + 0.08, y: 4.0, w: w - 0.16, h: 0.7, margin: 0, fontSize: n > 5 ? 16 : 18, bold: true, color: this.S.text1, align: "center", valign: "middle", isTextBox: true, objectName: head });
      s.addText(this.words(text), { x: x + 0.1, y: 4.72, w: w - 0.2, h: 2.0, margin: 0, fontSize: 14, color: this.S.text1, align: "center", valign: "top", isTextBox: true, objectName: `Text ${i + 1}` });
    }
  }
  async numbers(title, items, notes, { say } = {}) {
    const s = this.slide("DARK", title, notes), n = items.length, gap = 0.35, w = (WIDE - gap * (n - 1)) / n;
    items.forEach(([big, head, text], i) => {
      const x = X + i * (w + gap), size = big.length > 8 ? 40 : big.length > 6 ? 48 : 60;
      s.addText(big, { x, y: 2.0, w, h: 1.2, margin: 0, fontSize: n > 3 ? Math.min(size, 46) : size, bold: true, fontFace: THEME.headFontFace, color: "FFD08A", valign: "bottom", isTextBox: true, objectName: `Number ${i + 1}` });
      s.addText([{ text: head, options: { bold: true, fontSize: 20, breakLine: true } }, ...this.words(text, { fontSize: 15, color: this.S.background2 })], { x, y: 3.35, w, h: 2.1, margin: 0, color: this.S.background1, valign: "top", isTextBox: true, objectName: head });
    });
    if (say) s.addText(this.words(say), { x: X, y: 5.75, w: WIDE, h: 0.8, margin: 0, fontSize: 18, color: this.S.background1, valign: "middle", isTextBox: true, objectName: "Message" });
  }
  async quote(text, who, notes) {
    const s = this.slide("DARK", null, notes);
    s.addImage({ data: await iconPng("Quotes", C.orange), x: X, y: 1.05, w: 1.1, h: 1.1, rotate: 180, altText: "Quote", objectName: "Quote mark" });
    s.addText(this.words(text), { x: X, y: 2.3, w: 11.2, h: 2.7, margin: 0, fontSize: 36, bold: true, fontFace: THEME.headFontFace, color: this.S.background1, valign: "top", isTextBox: true, objectName: "Quote" });
    s.addText(who, { x: X, y: 5.2, w: 11, h: 0.8, margin: 0, fontSize: 18, color: this.S.background2, valign: "top", isTextBox: true, objectName: "Who" });
  }
  async table(title, rows, notes, { widths, sub, size = 15 } = {}) {
    const s = this.slide("PAGE", title, notes);
    if (sub) s.addText(this.words(sub), { x: X, y: 1.22, w: WIDE, h: 0.36, margin: 0, fontSize: 16, color: this.S.accent3, isTextBox: true, objectName: "Subtitle" });
    const total = (widths || rows[0].map(() => 1)).reduce((a, b) => a + b, 0), h = Math.min(0.72, 4.95 / rows.length);
    s.addTable(rows.map((r, i) => r.map((cell, k) => ({ text: this.words(cell, i === 0 || k === 0 ? { bold: true } : {}), options: { fontSize: size, valign: "middle", align: "left", color: this.S.text1, fill: { color: i === 0 ? this.S.background2 : this.S.background1 }, border: [{ type: "none" }, { type: "none" }, { type: "solid", pt: 1, color: C.line }, { type: "none" }], margin: [0.04, 0.11, 0.04, 0.11] } }))), { x: X, y: 1.8, w: WIDE, colW: (widths || rows[0].map(() => 1)).map((v) => (v / total) * WIDE), rowH: h, objectName: "Table" });
  }
  async closing(title, items, next, notes) {
    const s = this.slide("DARK", title, notes), h = Math.min(0.95, 4.3 / items.length);
    for (const [i, [icon, text]] of items.entries()) {
      await this.disc(s, icon, X, 1.65 + i * h, 0.56, "accent2", C.ink);
      s.addText(this.words(text), { x: X + 0.85, y: 1.6 + i * h, w: 10.9, h: 0.66, margin: 0, fontSize: 19, color: this.S.background1, valign: "middle", isTextBox: true, objectName: `Point ${i + 1}` });
    }
    s.addText([{ text: "Next  ", options: { bold: true, color: "FFD08A" } }, ...this.words(next)], { x: X, y: 6.05, w: WIDE, h: 0.7, margin: 0, fontSize: 17, color: this.S.background2, valign: "middle", isTextBox: true, objectName: "Next" });
  }
  async save(out) {
    fs.mkdirSync(path.dirname(out), { recursive: true });
    const zip = await JSZip.loadAsync(await this.pres.write({ outputType: "nodebuffer" })), c = THEME.colors;
    Object.keys(zip.files).filter((f) => zip.files[f].dir).forEach((f) => delete zip.files[f]);                                // folders have no place in an Office file
    for (const name of Object.keys(zip.files).filter((f) => /ppt\/slides\/slide\d+\.xml$/.test(f))) {                         // a paragraph has its settings once, not once per bold word
      const xml = await zip.file(name).async("string");
      zip.file(name, xml.replace(/<a:p>[\s\S]*?<\/a:p>/g, (p) => { let n = 0; return p.replace(/<a:pPr(?:\s[^>]*)?(?:\/>|>[\s\S]*?<\/a:pPr>)/g, (m) => (n++ ? "" : m)); }), { createFolders: false });
    }
    // our colours go into the theme of the file
    for (const name of Object.keys(zip.files).filter((f) => /ppt\/theme\/theme\d+\.xml$/.test(f))) {
      const xml = await zip.file(name).async("string"), scheme = `<a:clrScheme name="${THEME.name}">${["dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6", "hlink", "folHlink"].map((k) => `<a:${k}><a:srgbClr val="${c[k]}"/></a:${k}>`).join("")}</a:clrScheme>`;
      zip.file(name, xml.replace(/<a:clrScheme[\s\S]*?<\/a:clrScheme>/, scheme).replace(/<a:theme ([^>]*)name="[^"]*"/, `<a:theme $1name="${THEME.name}"`), { createFolders: false });
    }
    fs.writeFileSync(out, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE", compressionOptions: { level: 9 } }));
    console.log(`   ${path.relative(ROOT, out)}  ${this.count} slides  ${Math.round(fs.statSync(out).size / 1024)} KB`);
    return this.problems;
  }
}
async function build(nr, content) {
  const deck = new Deck(nr, content.book), name = path.basename(folder(nr));
  await deck.frames();
  await content.deck(deck, content.sheets || {});
  return (await deck.save(path.join(ROOT, folder(nr), "slides", `${name}.pptx`))).map((p) => `${nr} ${p}`);
}
module.exports = { Deck, build };
