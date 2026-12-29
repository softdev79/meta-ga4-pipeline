// Colours and small helpers that everything shares.
const path = require("path");
const React = require("react");
const { renderToStaticMarkup } = require("react-dom/server");
const pi = require("react-icons/pi");
const sharp = require("sharp");

const ROOT = path.resolve(__dirname, "../../..");
const C = { green: "0B5D45", orange: "F26B21", ink: "12263A", slate: "5B6B7A", mint: "E3F1EB", pale: "F3F8F6", line: "C3D3CC", white: "FFFFFF" };
const FOLDERS = ["00-start-here", "01-fde-launchpad", "02-ingestion-pipeline", "03-platform-backend", "04-ops-dashboard", "05-production-rag", "06-agents-integration", "07-system-design",
  "08-enterprise-ai-architecture", "09-linux-networking-shell", "10-docker-kubernetes", "11-aws-terraform", "12-reliability-ha-dr", "13-security-incident-response", "14-capstone-hiring"];
const folder = (nr) => (nr === "lab" ? "fde-lab" : FOLDERS[Number(nr)]);

const fonts = ["besley/600", "besley/700", "overpass/400", "overpass/400-italic", "overpass/600", "overpass/700", "overpass/800", "overpass-mono/400", "overpass-mono/600"]
  .map((f) => `@import url("file://${path.join(__dirname, "../node_modules/@fontsource", f)}.css");`).join("\n");

// An icon by its short name: "Truck" is PiTruckFill
function iconSvg(name, color = C.green) {
  const Icon = pi[`Pi${name}Fill`] || pi[`Pi${name}`] || pi[`Pi${name}Bold`];
  if (!Icon) throw new Error(`There is no icon "${name}"`);
  return renderToStaticMarkup(React.createElement(Icon, { color: `#${color}`, size: "100%" }));
}
const pngs = new Map();
async function iconPng(name, color) {
  const key = `${name}/${color}`;
  if (!pngs.has(key)) pngs.set(key, "image/png;base64," + (await sharp(Buffer.from(iconSvg(name, color).replace(/width="100%" height="100%"|height="100%" width="100%"/, 'width="256" height="256"'))).resize(256, 256).png().toBuffer()).toString("base64"));
  return pngs.get(key);
}

const escape = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
// "a **bold** word and `code`" -> pieces
function runs(text) {
  return String(text).split(/(\*\*[^*]+\*\*|`[^`]+`)/).filter(Boolean).map((t) =>
    t.startsWith("**") ? { text: t.slice(2, -2), bold: true } : t.startsWith("`") ? { text: t.slice(1, -1), code: true } : { text: t });
}
const rich = (text) => runs(text).map((r) => (r.bold ? `<b>${escape(r.text)}</b>` : r.code ? `<code>${escape(r.text)}</code>` : escape(r.text))).join("").replace(/\n/g, "<br>");

// Lines like on a map of the mountains. The same seed always gives the same hills.
function contours(seed, cx, cy, rings, step, squash = 0.72) {
  let s = seed * 7919 + 13;
  const chance = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const waves = [2, 3, 4, 5].map((k) => [k, (chance() - 0.5) * (0.62 / k), chance() * 6.28]);
  const lines = [];
  for (let r = 1; r <= rings; r++) {
    const points = [];
    for (let i = 0; i < 72; i++) {
      const a = (i / 72) * Math.PI * 2;
      const wave = waves.reduce((sum, [k, size, turn]) => sum + size * Math.sin(k * a + turn + r * 0.05), 1);
      points.push([cx + Math.cos(a) * r * step * wave, cy + Math.sin(a) * r * step * wave * squash]);
    }
    const mid = (p, q) => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
    let d = `M${mid(points[71], points[0]).map((v) => v.toFixed(1))}`;
    points.forEach((p, i) => { d += `Q${p.map((v) => v.toFixed(1))} ${mid(p, points[(i + 1) % 72]).map((v) => v.toFixed(1))}`; });
    lines.push(d + "Z");
  }
  return lines;
}

// "M03|The platform backend": a grid reference like on a map
const foot = (ref) => { const [mark, name] = ref.split("|"); return `<footer><b>${escape(mark)}</b>${escape(name || "")}</footer>`; };

module.exports = { foot, ROOT, C, FOLDERS, folder, fonts, iconSvg, iconPng, escape, runs, rich, contours, sharp };
