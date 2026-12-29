// node build.js pictures [03 [part of a name]]      node build.js decks [03]      node build.js handbooks [03]      node build.js all
const fs = require("fs");
const path = require("path");
const { browser, sheetsToPng, scenesToJpeg } = require("./lib/pictures");

async function main() {
  const [what = "all", nr, only] = process.argv.slice(2);
  const numbers = fs.readdirSync(path.join(__dirname, "content")).map((f) => f.replace(".js", "")).filter((n) => !nr || n === nr);
  const b = await browser(), problems = [];
  for (const n of numbers) {
    const content = require(`./content/${n}.js`);
    if (["pictures", "all"].includes(what)) {
      problems.push(...(await sheetsToPng(b, n, content.sheets || {}, only)));
      await scenesToJpeg(b, n, content.scenes || {}, only);
    }
    if (["decks", "all"].includes(what) && content.deck) problems.push(...(await require("./lib/deck").build(n, content)));
    if (["handbooks", "all"].includes(what)) await require("./lib/handbook").build(b, n, content);
  }
  await b.close();
  problems.forEach((p) => console.log(`!! ${p}`));
  console.log(`${what}: ${numbers.join(" ")}  ${problems.length ? `${problems.length} problems` : "fine"}`);
}
main().catch((e) => { console.error(e); process.exit(1); });
