// node books.js guide          the overview of the whole program as one PDF
// node books.js interview      the 109 questions and answers of the interview trainer as one PDF
const { execFileSync } = require("child_process");
const fs = require("fs"), os = require("os"), path = require("path");
const { ROOT, FOLDERS, folder } = require("./lib/brand");
const { browser } = require("./lib/pictures");
const { print } = require("./lib/handbook");

async function interview(b) {
  const base = path.join(ROOT, folder("14")), dir = fs.mkdtempSync(path.join(os.tmpdir(), "interview-"));
  const text = execFileSync("python3", ["-m", "interview", "book"], { cwd: path.join(base, "project"), encoding: "utf8" });
  const [intro, ...modules] = text.split(/^## /m);
  const how = `

## Alone

1. Choose the module in which you feel least sure.
2. Read only the question. Answer **aloud**, for one minute, with an example of your own.
3. Then read *Listens for*. How many of the points did you say?
4. Read the good answer. Take over the idea, not the sentences.
5. Answer what they ask back. That is where most people stop.

## With a friend

Your friend reads the question and counts the points of *Listens for*. They ask back once, and tell you at the end what they believed and what they did not. Thirty minutes, five questions, then change places.

## Honestly

The answers speak about Meridian, the invented client of this program. Tell your own stories: what you have built, measured and broken yourself. If you say "in my practice project", nobody minds. If you tell somebody else's story as your own, the second question will show it.
`;
  const chapters = [intro.replace(/^# .*/, "# How to use this book").trimEnd() + how, ...modules.map((m) => `# ${m.replace(/^### /gm, "### ")}`)].map((words, i) => {
    const file = path.join(dir, `${String(i).padStart(2, "0")}.md`);
    fs.writeFileSync(file, words);
    return { part: "", file, id: `q-${i}` };
  });
  await print(b, { chapters, mark: "M14", title: "The Interview Book", sub: "109 questions, each with a good answer, and the question that comes back", scene: path.join(base, "images/cover.jpg"), foot: "M14   The Interview Book", out: path.join(base, "handbook/interview-book.pdf") });
  fs.rmSync(dir, { recursive: true });
}

async function guide(b) {
  const file = (...p) => path.join(ROOT, ...p), start = folder("00"), of = (part, files) => files.map((f) => ({ part, file: f, id: `g-${path.relative(ROOT, f).replace(/[^a-z0-9]/gi, "-")}` }));
  const chapters = [...of("The program", [file("README.md"), ...["07-meridian.md", "08-study-plan.md", "05-free-tier-ledger.md"].map((f) => file(start, f))]),
    ...of("The modules", FOLDERS.slice(1).map((f) => file(f, "README.md"))), ...of("More", [file("fde-lab/README.md"), file(start, "06-glossary.md")])];
  await print(b, { chapters, mark: "FDE", title: "The Program Guide", sub: "Become a Forward Deployed Engineer: fourteen modules, one client, one free account", scene: file(start, "images/cover.jpg"), foot: "FDE   The Program Guide", out: file(start, "handbook/program-guide.pdf") });
}

const all = { guide, interview };
(async () => {
  const b = await browser();
  for (const name of process.argv[2] ? [process.argv[2]] : Object.keys(all)) await all[name](b);
  await b.close();
})().catch((e) => { console.error(e); process.exit(1); });
