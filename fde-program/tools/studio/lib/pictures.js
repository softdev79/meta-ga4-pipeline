// Sheets -> PNG, scenes -> JPEG. Complains when a text does not fit into its box.
const fs = require("fs");
const os = require("os");
const path = require("path");
const { ROOT, folder, sharp } = require("./brand");
const { html } = require("./sheet");
const { Chart, picture } = require("./chart");

async function browser() {
  let pw;
  try { pw = require("playwright"); } catch { pw = require(path.join(require("child_process").execSync("npm root -g").toString().trim(), "playwright")); }
  return pw.chromium.launch();
}

async function sheetsToPng(b, nr, sheets, only) {
  const dir = path.join(ROOT, folder(nr), "images"), problems = [];
  fs.mkdirSync(dir, { recursive: true });
  await Promise.all(Object.entries(sheets).filter(([name]) => !only || name.includes(only)).map(async ([name, sheet]) => {
    const page = await b.newPage({ viewport: { width: 1600, height: Math.round(212 + sheet.height * 100) }, deviceScaleFactor: 2 });
    const file = path.join(os.tmpdir(), `sheet-${process.pid}-${nr}-${name}.html`);      // from a file, so that the page may load the fonts
    fs.writeFileSync(file, sheet instanceof Chart ? picture(sheet) : html(sheet));
    await page.goto(`file://${file}`, { waitUntil: "load" });
    fs.unlinkSync(file);
    await page.evaluate(() => document.fonts.ready);
    const found = await page.evaluate(() => {
      const out = [], main = document.querySelector("main").getBoundingClientRect();
      for (const box of document.querySelectorAll(".box")) {
        const s = box.querySelector("span").getBoundingClientRect(), r = box.getBoundingClientRect();
        if (s.height > r.height - 4 || s.width > r.width - 8 || box.scrollWidth > box.clientWidth + 1) out.push(`the text "${box.dataset.fit}" does not fit into its box`);
        if (r.right > main.right + 1 || r.left < main.left - 1 || r.bottom > main.bottom + 1) out.push(`the box "${box.dataset.fit}" is outside of the picture`);
      }
      for (const t of document.querySelectorAll(".text,.label")) { const r = t.getBoundingClientRect(); if (r.right > 1592 || r.left < 8 || r.bottom > innerHeight - 40) out.push(`the text "${t.textContent}" is outside`); }
      const labels = [...document.querySelectorAll(".label")], boxes = [...document.querySelectorAll(".box,.label,.text")];
      for (const l of labels) for (const o of boxes) {
        if (l === o) continue;
        const a = l.getBoundingClientRect(), b = o.getBoundingClientRect(), wide = Math.min(a.right, b.right) - Math.max(a.left, b.left), high = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
        if (wide > 6 && high > 6) out.push(`the label "${l.textContent}" lies on "${(o.dataset.fit || o.textContent).slice(0, 40)}"`);
      }
      return out;
    });
    problems.push(...found.map((p) => `${nr}/${name}: ${p}`));
    const shot = await page.screenshot();
    await sharp(shot).png({ palette: true, colours: 160, compressionLevel: 9, effort: 9 }).toFile(path.join(dir, `${name}.png`));
    await page.close();
  }));
  return problems;
}

async function scenesToJpeg(b, nr, scenes, only) {
  const dir = path.join(ROOT, folder(nr), "images");
  fs.mkdirSync(dir, { recursive: true });
  await Promise.all(Object.entries(scenes).filter(([name]) => !only || name.includes(only)).map(async ([name, svg]) => {
    const page = await b.newPage({ viewport: { width: 1600, height: 900 } });
    await page.setContent(`<!doctype html><style>body{margin:0}svg{display:block}</style>${svg}`);
    await sharp(await page.screenshot()).jpeg({ quality: 84, mozjpeg: true }).toFile(path.join(dir, `${name}.jpg`));
    await page.close();
  }));
}
module.exports = { browser, sheetsToPng, scenesToJpeg };
