// All texts of a module -> one PDF to print or to read in the train.
const fs = require("fs");
const os = require("os");
const path = require("path");
const { pathToFileURL } = require("url");
const hljs = require("highlight.js");
const MarkdownIt = require("markdown-it");
const { ROOT, C, folder, fonts, escape, contours, sharp } = require("./brand");

const slug = (s) => s.toLowerCase().replace(/<[^>]+>|&[a-z]+;/g, "").replace(/[^\p{L}\p{N}\s-]/gu, "").trim().replace(/\s/g, "-");
const COLOR = { NOTE: ["Note", "E3F1EB", "0B5D45"], TIP: ["Tip", "E3F1EB", "0B5D45"], IMPORTANT: ["Important", "FDE9DE", "C24E0C"], WARNING: ["Careful", "FDE9DE", "C24E0C"], CAUTION: ["Danger", "FDE9DE", "C24E0C"] };

function markdown(file, chapter, chapters) {
  const md = new MarkdownIt({ html: true, linkify: true, highlight: (code, lang) => (lang && hljs.getLanguage(lang) ? hljs.highlight(code, { language: lang }).value : escape(code)) });
  const dir = path.dirname(file), seen = {};
  md.renderer.rules.heading_open = (t, i) => {
    const words = t[i + 1].content.replace(/[`*]/g, ""), id = slug(words); seen[id] = (seen[id] ?? -1) + 1;
    return `<${t[i].tag} id="${chapter}--${id}${seen[id] ? `-${seen[id]}` : ""}">`;
  };
  const image = md.renderer.rules.image;
  md.renderer.rules.image = (t, i, o, e, self) => {
    const src = t[i].attrGet("src");
    if (!/^https?:/.test(src)) { const f = path.resolve(dir, src); if (!fs.existsSync(f)) throw new Error(`${file}: the picture ${src} does not exist`); t[i].attrSet("src", pathToFileURL(f).href); }
    return image(t, i, o, e, self);
  };
  md.renderer.rules.link_open = (t, i, o, e, self) => {
    const href = t[i].attrGet("href"), [to, hash] = href.split("#");
    if (/^(https?|mailto):/.test(href)) return self.renderToken(t, i, o);
    const other = to ? chapters.find((c) => c.file === path.resolve(dir, to) || c.file === path.resolve(dir, to, "README.md")) : { id: chapter };
    if (other) return `<a href="#${other.id}${hash ? `--${hash}` : ""}">`;
    return '<a class="file">';                                                                   // a file of the project: only its name
  };
  let text = fs.readFileSync(file, "utf8").replace(/<!--[\s\S]*?-->/g, "").replace(/^!\[[^\n]*\n/, "").replace(/^Next[\w ]*: \[[^\n]*$/gm, "");      // on paper nobody needs the cover twice or a link to the next page
  text = text.replace(/<details(?: open)?>\s*<summary>([\s\S]*?)<\/summary>/g, (_, s) => `<div class="answer"><p class="answer-head">${s.replace(/<\/?b>/g, "")}</p>\n`).replace(/<\/details>/g, "\n</div>");
  return md.render(text).replace(/<blockquote>\s*<p>\[!(\w+)\]\s*(<br>)?/g, (_, k) => `<blockquote class="call" style="background:#${COLOR[k][1]}"><p><b class="call-head" style="color:#${COLOR[k][2]}">${COLOR[k][0]}</b>`).replace(/<img ([^>]*)>/g, "<figure><img $1></figure>").replace(/<p>(<figure>[\s\S]*?<\/figure>)<\/p>/g, "$1").replace(/<li>(<p>)?\[[ x]\] /g, '<li class="todo">$1').replace(/<pre>[\s\S]*?<\/pre>/g, (p) => (p.split("\n").length < 26 ? p.replace("<pre>", '<pre class="whole">') : p));
}

const css = `${fonts}
@page{size:A4;margin:20mm 18mm 19mm;@bottom-right{content:counter(page);font:600 9pt Overpass;color:#${C.slate}}@bottom-left{content:var(--foot);font:400 8.5pt Overpass;color:#${C.slate}}}
@page cover{margin:0;@bottom-right{content:none}@bottom-left{content:none}}
*{box-sizing:border-box} html{--foot:""} body{margin:0;font:400 10.2pt/1.52 Overpass;color:#${C.ink}}
.cover{page:cover;width:210mm;height:296.5mm;position:relative;background:#${C.green};color:#fff;overflow:hidden;break-after:page} .cover img{position:absolute;top:0;left:0;width:210mm;height:118.1mm;object-fit:cover}
.cover svg{position:absolute;left:0;top:118mm;width:210mm;height:179mm} .cover svg path{fill:none;stroke:#2F7F66;stroke-width:1.4}
.cover .words{position:absolute;left:20mm;right:20mm;top:138mm} .cover .mark{font:800 15pt Overpass;color:#${C.orange};letter-spacing:.06em} .cover h1{font:700 32pt/1.12 Besley;color:#fff;margin:5mm 0 6mm;border:0} .cover p{font-size:13pt;line-height:1.45;color:#E3F1EB;max-width:140mm} .cover .small{position:absolute;left:20mm;right:20mm;bottom:16mm;font-size:9pt;color:#BFDDD1}
.toc{break-after:page} .toc h2{font:700 21pt Besley;color:#${C.green};margin:0 0 7mm} .toc a{display:flex;gap:3mm;color:#${C.ink};text-decoration:none;padding:1.4mm 0;align-items:baseline} .toc i{flex:1;border-bottom:1.2px dotted #A9B8B1;transform:translateY(-1mm)} .toc .part{font-weight:700;color:#${C.green};margin-top:4mm;font-size:11pt} .toc span:last-child{min-width:7mm;text-align:right}
.chapter{break-before:page} h1{font:700 23pt/1.18 Besley;color:#${C.green};margin:0 0 5mm} h2{font:700 14.5pt/1.25 Besley;color:#${C.green};margin:7.5mm 0 2.2mm;break-after:avoid} h3{font:700 11.4pt/1.3 Overpass;margin:5mm 0 1.4mm;break-after:avoid} h4{font:700 10.2pt Overpass;margin:4mm 0 1mm;break-after:avoid}
p{margin:0 0 2.6mm} ul,ol{margin:0 0 3mm;padding-left:6mm} li{margin:0 0 1mm} li>p{margin-bottom:1mm} a{color:#0A6B8A;text-decoration:none} a.file{color:inherit} hr{border:0;border-top:1px solid #${C.line};margin:6mm 0}
figure{margin:3.5mm 0 4.5mm;break-inside:avoid} figure img{width:100%;max-height:200mm;object-fit:contain;border:1px solid #${C.mint};border-radius:2.5mm} 
code{font:400 .89em "Overpass Mono";background:#${C.pale};border-radius:1mm;padding:.2mm 1mm} pre{background:#${C.pale};border:1px solid #${C.mint};border-radius:2mm;padding:3mm 3.6mm;margin:2mm 0 3.6mm;white-space:pre-wrap;overflow-wrap:anywhere;break-inside:auto;line-height:1.38} pre.whole{break-inside:avoid} pre code{font-size:7.9pt;background:none;padding:0;overflow-wrap:anywhere}
.hljs-comment,.hljs-quote{color:#5B6B7A;font-style:normal} .hljs-keyword,.hljs-selector-tag,.hljs-built_in,.hljs-literal{color:#0B5D45;font-weight:600} .hljs-string,.hljs-regexp{color:#A8430A} .hljs-number,.hljs-attr,.hljs-variable,.hljs-title{color:#1F5E93}
table{border-collapse:collapse;width:100%;margin:2mm 0 4.5mm;font-size:9.1pt;line-height:1.4} thead{display:table-header-group} tr{break-inside:avoid} thead:not(:has(th:not(:empty))){display:none} th{text-align:left;background:#${C.mint};padding:1.7mm 2.4mm;font-weight:700} td{padding:1.7mm 2.4mm;border-bottom:1px solid #DDE7E2;vertical-align:top} td code,th code{overflow-wrap:anywhere}
blockquote{margin:3mm 0 4mm;padding:3.2mm 4.4mm 1mm;background:#${C.pale};border-radius:2.5mm;break-inside:avoid} .call-head{display:block;font-size:9pt;margin-bottom:.6mm} .answer{margin:1.5mm 0 4mm;padding:2.6mm 4mm .8mm;background:#${C.pale};border-radius:2.5mm;font-size:9.5pt} .answer-head{font-weight:700;color:#${C.green};font-size:9pt;margin-bottom:.8mm}
li.todo{list-style:none;position:relative} li.todo::before{content:"";position:absolute;left:-5.6mm;top:.9mm;width:3mm;height:3mm;border:1.2px solid #${C.slate};border-radius:.6mm} p:has(+.answer){break-after:avoid} .answer{break-inside:avoid}`;

function chaptersOf(nr) {
  const base = path.join(ROOT, folder(nr)), list = (dir) => (fs.existsSync(path.join(base, dir)) ? fs.readdirSync(path.join(base, dir)).filter((f) => f.endsWith(".md")).sort().map((f) => path.join(base, dir, f)) : []);
  const files = [["", [path.join(base, "README.md"), ...(fs.existsSync(base) ? fs.readdirSync(base).filter((f) => /^\d\d-.*\.md$/.test(f)).sort().map((f) => path.join(base, f)) : [])]], ["Lessons", list("lessons")], ["Labs", list("labs")], ["Project", [path.join(base, "project/README.md")]], ["Templates", list("templates")], ["Quiz", [path.join(base, "quiz.md")]]];
  return files.flatMap(([part, all]) => all.filter((f) => fs.existsSync(f)).map((file) => ({ part, file, id: `c-${slug(path.relative(base, file).replace(/[/.]/g, " "))}` })));
}

async function print(b, { chapters, title, sub, mark, scene, foot, out }) {
  const bodies = chapters.map((c) => { const html = markdown(c.file, c.id, chapters); c.title = (html.match(/<h1[^>]*>([\s\S]*?)<\/h1>/) || [, c.id])[1].replace(/<[^>]+>/g, ""); return `<section class="chapter" id="${c.id}">${html}</section>`; });
  const hills = contours(title.length, 620, 420, 13, 46).map((d) => `<path d="${d}"/>`).join("");
  const small = fs.mkdtempSync(path.join(os.tmpdir(), "book-"));                               // 300 dots per inch are enough on paper
  for (const [i, html] of bodies.entries()) for (const [, url] of html.matchAll(/<img src="(file:[^"]+\.png)"/g)) {
    const from = new URL(url), to = path.join(small, path.basename(from.pathname, ".png") + ".jpg");
    if (!fs.existsSync(to)) await sharp(decodeURIComponent(from.pathname)).resize({ width: 2000, withoutEnlargement: true }).flatten({ background: "#fff" }).jpeg({ quality: 84, chromaSubsampling: "4:4:4", mozjpeg: true }).toFile(to);
    bodies[i] = bodies[i].replaceAll(url, pathToFileURL(to).href);
  }
  const page = await b.newPage(), file = path.join(os.tmpdir(), `book-${process.pid}-${path.basename(out)}.html`);
  const write = async (pages) => {
    let part = null;
    const toc = chapters.map((c) => { const head = c.part && c.part !== part ? `<div class="part">${c.part}</div>` : ""; part = c.part; return `${head}<a href="#${c.id}"><span>${c.title}</span><i></i><span>${pages ? pages[c.id] : 0}</span></a>`; }).join("");
    fs.writeFileSync(file, `<!doctype html><html lang="en" style='--foot:"${foot.replace(/"/g, "")}"'><meta charset="utf-8"><title>${escape(title)}</title><style>${css}</style><body><div class="cover">${scene ? `<img src="${pathToFileURL(scene)}" alt="">` : ""}<svg viewBox="0 0 800 680">${hills}</svg><div class="words"><div class="mark">${escape(mark)}</div><h1>${escape(title)}</h1><p>${escape(sub)}</p></div><div class="small">Self-study material for future Forward Deployed Engineers. Meridian Retail and all people in it are invented. This is an independent project and not connected with any training company.</div></div><div class="toc"><h2>Contents</h2>${toc}</div>${bodies.join("")}</body></html>`);
    await page.goto(pathToFileURL(file).href, { waitUntil: "load" });
    await page.evaluate(() => document.fonts.ready);
    return page.pdf({ preferCSSPageSize: true, printBackground: true, outline: true, tagged: true });
  };
  const { getDocument } = await import("pdfjs-dist/legacy/build/pdf.mjs");
  const first = await getDocument({ data: new Uint8Array(await write()), verbosity: 0 }).promise, pages = {};
  const links = await (await first.getPage(2)).getAnnotations();                                 // the table of contents knows where its links go
  const more = first.numPages > 3 ? await (await first.getPage(3)).getAnnotations() : [];
  for (const l of [...links, ...more]) { const dest = typeof l.dest === "string" ? await first.getDestination(l.dest) : l.dest; if (dest && typeof l.dest === "string") pages[decodeURIComponent(l.dest)] ??= (await first.getPageIndex(dest[0])) + 1; }
  const missing = chapters.filter((c) => !pages[c.id]);
  if (missing.length) throw new Error(`No page number for ${missing.map((c) => c.id)}`);
  fs.mkdirSync(path.dirname(out), { recursive: true });
  fs.writeFileSync(out, await write(pages));
  fs.unlinkSync(file); fs.rmSync(small, { recursive: true });
  await page.close();
  console.log(`   ${path.relative(ROOT, out)}  ${first.numPages} pages  ${Math.round(fs.statSync(out).size / 1024)} KB`);
}

async function build(b, nr, content) {
  const base = path.join(ROOT, folder(nr)), chapters = chaptersOf(nr);
  if (!chapters.length || !content.book || content.handbook === false) return;
  const scene = path.join(base, "images/cover.jpg");
  await print(b, { chapters, ...content.book, scene: fs.existsSync(scene) ? scene : null, foot: `${content.book.mark}   ${content.book.title}`, out: path.join(base, "handbook", `${path.basename(base)}-handbook.pdf`) });
}
module.exports = { build, print, slug };
