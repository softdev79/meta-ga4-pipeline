const { Sheet, talk } = require("../lib/sheet");
const { bars, lines } = require("../lib/chart");
const s = require("../lib/scene");
const REF = "M02|The Ingestion Pipeline";
const sheets = {};

sheets["pipeline"] = new Sheet(REF, "The night shift in one picture", "Read a batch, check every record, load the good ones, park the bad ones, move the bookmark")
  .zone("Inside Meridian's network", 0, 0, 10.1, 6.0, "dash")
  .box("old", 0.3, 1.7, 2.7, 1.5, "Old database\n5 safe views", { icon: "Database", kind: "dark" })
  .box("read", 3.9, 0.7, 2.6, 1.2, "Read\n500 rows", { icon: "DownloadSimple", kind: "main" }).box("check", 3.9, 2.9, 2.6, 1.2, "Check\nevery record", { icon: "MagnifyingGlass", kind: "main" })
  .box("good", 7.4, 0.7, 2.4, 1.2, "Clean\ntables", { icon: "Table", kind: "main" }).box("bad", 7.4, 2.5, 2.4, 1.2, "Quarantine\n+ reason", { icon: "Warning", kind: "hot" }).box("mark", 7.4, 4.2, 2.4, 1.2, "Bookmark", { icon: "BookmarkSimple", kind: "soft" })
  .arrow("old>read.left").arrow("read>check").arrow("check.right>good.left").arrow("check.right>bad.left").arrow("check.right>mark.left").arrow("mark.bottom>old.bottom", "tomorrow only what is new", { via: [[8.6, 5.68], [1.65, 5.68]], dash: true })
  .box("s3", 11.4, 0.7, 3.4, 1.2, "Cloud storage\nfile + promise", { icon: "Cloud", kind: "soft" }).box("alarm", 11.4, 3.0, 3.4, 1.2, "Alarm\nbad file, or no file", { icon: "Bell", kind: "hot" })
  .arrow("good>s3").arrow("s3>alarm", "checked");

sheets["stream"] = new Sheet(REF, "Carry it in your hands, not in a truck", "A generator hands over one batch, forgets it, and takes the next one", 5.3)
  .zone("Everything at once: 19.6 MB", 0, 0, 6.6, 5.0, "soft")
  .box("a1", 0.3, 1.9, 1.9, 1.1, "12,000\norders", { kind: "dark" }).box("a2", 3.3, 0.8, 3.0, 3.4, "One long list\nTen times more orders\nneed ten times\nmore memory", { icon: "Truck", top: true, kind: "hot" }).arrow("a1>a2")
  .zone("As a stream: 1.7 MB", 7.4, 0, 7.6, 5.0, "soft")
  .box("b1", 7.7, 1.9, 1.9, 1.1, "12,000\norders", { kind: "dark" }).box("b2", 10.55, 1.6, 1.75, 1.7, "One batch\nof 500", { kind: "main" }).box("b3", 13.1, 1.9, 1.6, 1.1, "Work", { kind: "soft" })
  .arrow("b1>b2").arrow("b2>b3").text(7.7, 3.7, 7.1, "The next batch comes when the work asks for it.\nTen times more orders: still one batch.", { size: 22 });

const paged = [1, 250, 500, 750, 999];
sheets["pages"] = lines(REF, "What does the next page cost?", "Time to read 1,000 rows out of one million, by page", { unit: "ms", xName: "page number", x: paged, xLabels: paged, series: [["OFFSET", [0.3, 2.8, 6.3, 7.7, 10.4]], ["bookmark", [0.3, 0.3, 0.4, 0.3, 0.4]]] });

sheets["check"] = new Sheet(REF, "Three gates for every order", "A record that fails keeps all its reasons, not only the first one", 5.9)
  .box("in", 0, 0.55, 2.3, 1.3, "Raw row\nonly texts", { icon: "FileText", kind: "dark" })
  .box("g1", 3.2, 0.3, 3.1, 1.8, "1. Readable?\ndate, amount,\nstatus, quantity", { icon: "Eye", kind: "main" }).box("g2", 7.2, 0.3, 3.1, 1.8, "2. Known?\ncustomer and\nproduct exist", { icon: "Users", kind: "main" }).box("g3", 11.2, 0.3, 3.5, 1.8, "3. Does it add up?\ntotal = sum of the\nlines, 1 paisa free", { icon: "Scales", kind: "main" })
  .arrow("in>g1").arrow("g1>g2").arrow("g2>g3")
  .box("q", 3.2, 3.9, 5.6, 1.6, "Quarantine: 238 orders\nthe raw row, every reason, the run", { icon: "Warning", kind: "hot" }).box("ok", 11.2, 3.9, 3.5, 1.6, "Clean: 11,762\nwhole numbers, real\ndates, 8 states", { icon: "CheckCircle", kind: "soft" })
  .arrow("g1.bottom>q.top", "", { kind: "hot" }).arrow("g2.bottom>q.top", "", { kind: "hot" }).arrow("g3.bottom>q.top", "no", { kind: "hot", t: 0.72 }).arrow("g3>ok", "yes", { kind: "main" })
  .text(0, 4.2, 3.0, "Repaired in the old system? It leaves **by itself** in the next run.", { size: 21 });

sheets["crash"] = talk(new Sheet(REF, "Somebody pulls the plug", "Data and bookmark are saved together. So the next start knows exactly where to go on"),
  [["pipe", "Pipeline", "Gear"], ["db", "Database", "Database", "dark"]],
  [["pipe>db", "batch 7: **500 orders + bookmark 6,820**, one transaction"], ["db->pipe", "saved"], ["pipe>db", "batch 8: 500 orders + bookmark ...", "hot"], ["=pipe,db", "Power cut. The database throws batch 8 away completely", "hot"], ["pipe>db", "next start: where was I?"], ["db->pipe", "bookmark 6,820"], ["pipe>db", "batch 8 again, from row 6,821. Nothing lost, nothing double"]]);

sheets["batches"] = bars(REF, "How big should a batch be?", "The whole night with 15,220 records. Every batch is one transaction on the disk", { unit: "seconds", left: 3.6, rows: [["1 record", 9.0], ["10 records", 1.7], ["100 records", 0.8], ["500 records", 0.7, "hot"], ["2,000 records", 0.7]] });

const plain = Array(80).fill(0), jitter = Array(80).fill(0);
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
for (let c = 0; c < 100; c++) { let a = 0, b = 0; for (const w of [1, 2, 4]) { a += w; b += rnd() * w; plain[Math.min(79, a * 10)]++; jitter[Math.min(79, Math.floor(b * 10))]++; } }
sheets["jitter"] = lines(REF, "A hundred programs try again", "Requests per tenth of a second, after the server fell over at second 0", { unit: "requests", xName: "seconds", x: plain.map((_, i) => i / 10), at: "max", max: 110, every: 10, right: 120, series: [["same waiting time for all", plain], ["random waiting time", jitter]] });

sheets["tests"] = new Sheet(REF, "Many small tests, a few big ones", "72 tests in seven seconds. You run them after every change", 5.7)
  .box("t4", 4.9, 0, 5.2, 1.15, "End to end: the real old database\n3 tests: did we catch exactly the 238?", { icon: "Flag", kind: "hot", size: 23 })
  .box("t3", 3.4, 1.4, 8.2, 1.15, "The pipeline: crash it, run it twice, change a row\n13 tests with a tiny world of ten orders", { icon: "Plugs", kind: "main", size: 23 })
  .box("t2", 1.7, 2.8, 11.6, 1.15, "One record: every kind of mistake, planted by hand\n9 tests for orders, stock and retries", { icon: "Bug", kind: "main", size: 23 })
  .box("t1", 0, 4.2, 15, 1.15, "One value: \"₹1,299.00\" becomes 129900\nmore than 35 examples, and hundreds of random ones from Hypothesis", { icon: "PuzzlePiece", kind: "soft", size: 23 });

sheets["landing"] = new Sheet(REF, "Who notices the silence?", "A file that never arrives makes no error. So somebody has to look for it", 5.9)
  .box("exp", 0, 0.5, 3.2, 1.5, "Export\nnight, inside\nthe network", { icon: "Gear", kind: "main" })
  .box("s3", 5.4, 0.2, 4.0, 2.1, "Bucket (S3)\norders.ndjson.gz\norders.manifest.json", { icon: "Archive", kind: "dark" })
  .box("fn", 11.3, 0.5, 3.6, 1.5, "Checker (Lambda)\ncounts and compares", { icon: "MagnifyingGlass", kind: "main" })
  .arrow("exp>s3", "data first,\nmanifest last").arrow("s3>fn", "wakes it up")
  .box("clock", 5.4, 4.1, 4.0, 1.4, "Alarm clock, 06:30\n\"Did they all arrive?\"", { icon: "Alarm", kind: "soft" }).box("mail", 11.3, 4.1, 3.6, 1.4, "E-mail to a person\n(SNS)", { icon: "EnvelopeSimple", kind: "hot" })
  .arrow("clock.right>fn.bottom", "every\nmorning", { via: [[10.35, 4.8], [10.35, 3.05], [12.092, 3.05]], to: 0.22, leg: 1 }).arrow("fn.bottom>mail.top", "rejected\nor missing", { kind: "hot", from: 0.72, to: 0.72 });

const { G, O, INK, SL, MI, W, G2, G3, G4, SUN, BOX, BOX2, GREY, rect, circ, path, line, text, at, map, person, rack, parcel, truck, tree, cloud, scene } = s;
const belt = (x, y, w) => rect(x, y, w, 30, INK, 15) + Array.from({ length: Math.floor(w / 62) }, (_, i) => circ(x + 30 + i * 62, y + 15, 9, GREY)).join("") + [0.12, 0.88].map((k) => rect(x + w * k - 9, y + 28, 18, 118, SL, 3)).join("");
const scenes = {
  cover: scene(map({ seed: 21, ground: 700, floor: "F1F6F3" }), circ(1385, 128, 54, SUN), cloud(1130, 150, 0.9), cloud(330, 120, 0.8),
    rect(70, 330, 300, 372, "9AA8A2", 14), rect(92, 352, 256, 350, "20364C", 8), rack(106, 690, 108, 7), rack(226, 690, 108, 7), rect(330, 560, 70, 96, "20364C", 6),
    belt(360, 640, 690), parcel(440, 640, 92, 74, BOX), parcel(560, 640, 70, 92, BOX2), parcel(890, 640, 96, 70, BOX),
    person(762, 716, { s: 1.42, skin: 2, hair: "short", shirt: G2, vest: O, pants: INK, helmet: SUN, look: -1, left: [-92, -196], right: [70, -118], glasses: 0 }),
    at(640, 432, circ(0, 0, 44, "EAF6FF") + `<circle cx="0" cy="0" r="44" fill="none" stroke="#${INK}" stroke-width="11"/>` + line([[31, 31], [66, 62]], INK, 15, 'stroke-linecap="round"')),
    at(930, 790, parcel(0, 0, 66, 60, BOX2), 1, -14), at(1032, 800, parcel(0, 0, 60, 56, BOX), 1, 12), rect(905, 786, 210, 92, "D9570F", 10), rect(893, 772, 234, 26, O, 8), text(1010, 847, "WHY?", 40, INK), 
    truck(1090, 716, 1.18, G, "MERIDIAN"), tree(60, 760, 0.9), tree(1548, 770, 1.0)),
};
const deck = async (d, sheets) => {
  await d.cover("The Ingestion Pipeline", "Python that works at night, when nobody is watching", "Ask the group: which program of yours runs right now, while you sit here? How would you notice that it stopped? This module is about programs that nobody watches.");
  d.part("The job");
  await d.story("The list that was two days old", { who: "Arjun Mehta", role: "Warehouse Operations Manager", icon: "Warehouse", quote: "On Tuesday we picked forty orders that were already cancelled. The list was from Sunday. Nobody told us.", facts: [["Moon", "The script died at night", "Row 7,214 had the date 31 February. Python stopped, and so did the export."], ["SpeakerSlash", "Nobody noticed", "No error reached a person. The file of Sunday was still there, and it looked fine."], ["Target", "What Arjun needs", "Every morning a fresh list, or a message that there is none."]] }, "Three things went wrong here, and only the first one is a bug. Collect them on the board: one bad row stopped everything, nobody was told, old data looked like new data. Each of them has its own lesson.");
  await d.diagram(sheets["pipeline"], "Follow one order through the picture. Stay at the three boxes on the right: clean, parked, and the bookmark are saved together. Everything runs inside the network of Meridian, as Harish wanted in Module 1.", { title: "The night shift in one picture" });
  d.part("Read");
  await d.diagram(sheets["stream"], "Ask: how much memory does your laptop have? How big is an export of five years? A stream has the same size on the first day and in five years.", { title: "Carry it in your hands, not in a truck" });
  await d.code("A generator hands over one batch", `
def stream(self, entity, after=0, size=500):
    while rows := self.batch(entity, after, size):
>>        yield rows
>>        after = rows[-1]["ROW_VER"]


SELECT TOP (500) * FROM fde.v_order
>>WHERE ROW_VER > 6820
ORDER BY ROW_VER`, [["HandArrowUp", "yield", "Hand one batch over and wait here. return would end the function."], ["BookmarkSimple", "The bookmark", "The last number we have seen. The next batch begins behind it."], ["Prohibit", "Not OFFSET", "OFFSET reads all skipped rows again, and rows that move get lost."]], "Show it live: python tools/measure.py memory. Then let somebody explain in one sentence what the difference between yield and return is.", { file: "sources.py" });
  await d.chart(sheets["pages"], [["ArrowsDownUp", "OFFSET counts from the start", "Page 999 reads 999,000 rows and throws 998,000 away."], ["BookmarkSimple", "A bookmark jumps", "The index leads straight to the row. Every page costs the same."]], "Measured with a million rows in SQLite. Ten milliseconds sound harmless. But every page gets slower than the one before, so ten times more rows cost a hundred times more time.", { title: "What does the next page cost?" });
  d.part("Check");
  await d.diagram(sheets["check"], "Take one broken order from the list of the learners and push it through the three gates. Important: we collect all reasons at once. Otherwise Harish repairs the date today, and tomorrow the same order comes back because of the customer.", { title: "Three gates for every order" });
  await d.code("Never guess", `
DATE_FORMATS = ("%Y-%m-%d %H:%M:%S", "%d/%m/%Y %H:%M",
                "%d-%b-%Y %H:%M", "%Y%m%d%H%M%S")

def parse_date(text):
    value = (text or "").strip()
    for pattern in DATE_FORMATS:
        try:
            return datetime.strptime(value, pattern)
        except ValueError:
            continue
>>    raise ValueError(f"unreadable date {text!r}")`, [["ListChecks", "A closed list", "Four styles that we know. Everything else is an error with a name."], ["CalendarX", "Is 03/04 in March or April?", "Ask the owner once, write it down, and never let a library guess."]], "Libraries exist that read nearly any date. That is exactly the danger: 03/04/2026 becomes the fourth of March, and nobody will ever look for it.", { file: "normalise.py", result: "unreadable date '31/02/2026 10:00'" });
  await d.compare("One bad row in twelve thousand", { icon: "ThumbsDown", head: "Two easy ways, both wrong", items: ["Crash: one typing mistake stops 11,999 good orders", "Skip: the shop is happy, and an order has disappeared", "Repair in silence: now the wrong number looks right"] }, { icon: "ThumbsUp", head: "Quarantine", items: ["The good ones go on, tonight", "The bad one waits, complete, with every reason", "A person decides, in the system where it was typed", "More than 5% bad? Then stop everything and ask"] }, "The last point is important. One bad row is a typing mistake. A hundred bad rows are a change that nobody told you about, for example a new scanner. Lab 2.3 plays exactly that.");
  d.part("Survive");
  await d.diagram(sheets["crash"], "Let the group guess first what happens if data and bookmark are saved separately. Data first: the batch comes twice. Bookmark first: the batch is lost for ever. Together: neither can happen.", { title: "Somebody pulls the plug" });
  await d.code("Data and bookmark: all or nothing", `
with target.transaction() as con:
    target.upsert(con, entity, good)
    target.quarantine(con, entity, run_id, rejected)
>>    target.save_checkpoint(con, entity, last_row_ver)


INSERT INTO orders (order_id, status, row_ver, ...)
VALUES (...)
>>ON CONFLICT (order_id) DO UPDATE
SET status = excluded.status, ...
>>WHERE excluded.row_ver >= orders.row_ver`, [["ShieldCheck", "One transaction", "A crash can never save one without the other."], ["ArrowsClockwise", "Upsert", "Load a record twice, and it is there once."], ["SortAscending", "Only newer wins", "An old copy cannot overwrite a newer one."]], "The word for this is idempotent: doing it twice is the same as doing it once. Live demo: start a run and kill it with kill -9. Then start it again.", { file: "pipeline.py, target.py" });
  await d.chart(sheets["jitter"], [["Lightning", "Green: a second attack", "A hundred programs wait exactly one second, and knock the server over again."], ["DiceFive", "Orange: roll the dice", "Everybody waits a random time. The server can get up."]], "This is called exponential backoff with jitter. The waiting time doubles, and the dice spread the crowd. Our pipeline does it in fifteen lines.", { title: "A hundred programs try again" });
  await d.table("What is worth a second try?", [["What happened", "Try again?", "Why"], ["The connection was cut", "Yes, with a pause", "It can heal by itself"], ["The server says \"I am busy\"", "Yes, with a longer pause", "It needs air"], ["The password is wrong", "**No**", "Five wrong tries lock the account"], ["The date is 31 February", "**No**", "It will still be 31 February tomorrow"], ["A bug in our code", "**No**", "It fails every time, only later"]], "The question is always: can this heal by itself? If not, a second try only costs time, and it hides the real reason.", { widths: [4.3, 3.3, 4.53] });
  d.part("Prove it");
  await d.diagram(sheets["tests"], "Read from the bottom to the top. The small ones tell you exactly which line is wrong. The big ones tell you that the parts fit together. You need both, but many more of the small ones.", { title: "Many small tests, a few big ones" });
  await d.numbers("One night in numbers", [["15,220", "records read", "customers, products, stock and orders, in 0.7 seconds"], ["238", "orders parked", "exactly those that we planted, not one more"], ["0", "lost or double", "even when we pull the plug in the middle of a batch"], ["1.7 MB", "of memory", "for twelve thousand orders, or twelve million"]], "The number 238 is not luck. The old database was built with exactly these mistakes, and a file holds the truth. In real life you do not have this file, so you agree the numbers with Finance: count and sum on both sides.");
  await d.diagram(sheets["landing"], "Two details. The manifest is sent last, so nobody reads half a file. And there is an alarm clock, because a program that never started cannot send an error message.", { title: "Who notices the silence?" });
  await d.closing("What to remember", [["HandArrowUp", "Read a little, hand it over, forget it"], ["Warning", "Never guess. Park it, with every reason"], ["BookmarkSimple", "Data and bookmark in one transaction"], ["DiceFive", "Try again only what can heal, and roll the dice"], ["Bell", "Somebody must notice when nothing happens"]], "Lab 2.1: the first night", "Close with the question from the beginning: how would you notice that your program stopped? Now everybody should have an answer with a clock in it.");
};
module.exports = { sheets, scenes, deck, book: { mark: "M02", title: "The Ingestion Pipeline", sub: "Python that works at night, when nobody is watching" } };
