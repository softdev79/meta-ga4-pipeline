// Module 7: pictures, slides and handbook. See ../README.md for the language used here.
const { Sheet, talk } = require("../lib/sheet"); const { bars, groups, lines } = require("../lib/chart"); const s = require("../lib/scene");
const REF = "M07|System design"; const sheets = {};
const { G, O, INK, SL, MI, W, G2, G3, G4, SUN, rect, circ, path, line, text, at, map, person, parcel, tree, cloud, flag } = s;

sheets["balancer"] = bars(REF, "One slow server decides", "The slowest 1% of all answers wait longer than this. Ten servers, one of them is four times slower", { unit: "ms", left: 3.4, rows: [["Round robin", 77137, "hot"], ["At random", 77177, "hot"], ["Least busy", 216], ["Two choices", 225]] });
sheets["ttl"] = groups(REF, "How long an answer lives", "Percent of all questions that the cache answers. 50,000 products", { unit: "%", left: 2.6, names: ["Normal day, 40 per second", "Black Friday, 2,000 per second"], rows: [["5 seconds", [30, 64]], ["30 seconds", [46, 79]], ["1 minute", [52, 85]], ["5 minutes", [66, 94]]] });
sheets["queue"] = new Sheet(REF, "A queue between shop and kitchen", "The wave stays in the queue. The kitchen works at its own speed", 5.8)
  .box("c", 0.2, 1.4, 2.3, 1.5, "Customers\n35 orders per second", { icon: "UsersThree", kind: "plain" })
  .box("s", 4.4, 1.4, 2.3, 1.5, "Shop\nsays “We have it”", { icon: "Storefront", kind: "main" })
  .box("q", 8.3, 1.4, 2.3, 1.5, "Queue\ngrows and shrinks", { icon: "Queue", kind: "hot" })
  .box("w", 12.4, 1.4, 2.4, 1.5, "Workers\n14 per second", { icon: "Gear", kind: "main" })
  .box("d", 12.4, 4.2, 2.4, 1.3, "Orders\nthe ticket is the key", { icon: "Database", kind: "dark" })
  .box("f", 8.3, 4.2, 2.3, 1.3, "Set aside\nafter 3 attempts", { icon: "Warning", kind: "bad" })
  .box("p", 4.4, 4.2, 2.3, 1.3, "A person\nlooks and repairs", { icon: "UserCircle", kind: "plain" })
  .arrow("c>s", "Buy").arrow("s>q", "order").arrow("q>w", "one by one").arrow("w>d", "saved once")
  .arrow("q>f", "broken", { dash: true }).arrow("f>p", "alarm", { kind: "hot" });
sheets["backlog"] = (() => {
  const rush = (m) => (m < 60 ? 1 : m < 75 ? 35 : m < 120 ? 14 : 5), run = (n, to) => { let q = 0; const out = []; for (let m = 0; m < 180; m++) { q = Math.max(0, q + (rush(m) - 2 * (to && q > 500 ? to : n)) * 60); if (m >= 40 && (m - 40) % 5 === 0) out.push(Math.round(q)); } return out; };
  const x = []; for (let m = 40; m < 180; m += 5) x.push(m);
  return lines(REF, "The sale is over, the line is not", "Orders that wait. The sale starts at minute 60, and one worker does 2 per second", { unit: "orders waiting", xName: "minutes", x, every: 4, at: [16, 8, null], series: [["7 workers", run(7)], ["12 workers", run(12)], ["7, and 25 when it grows", run(7, 25)]] });
})();
sheets["shed"] = (() => {
  const run = (limit) => { const q = [], out = []; for (let t = 0; t < 120; t++) { const n = t < 90 ? 150 : 50; for (let i = 0; i < n; i++) if (limit === null || q.length < limit) q.push(t + i / n); const done = q.splice(0, Math.min(100, q.length)); out.push(done.filter((c) => t + 1 - c <= 5).length); } return out; };
  const x = []; for (let t = 0; t < 120; t += 4) x.push(t);
  const pick = (a) => x.map((t) => a[t]);
  return lines(REF, "Useful answers per second", "150 visitors come per second, the server can do 100, and everybody leaves after 5 seconds", { unit: "useful answers per second", xName: "seconds", x, every: 5, max: 120, at: [22, 4], series: [["At most 200 in the line", pick(run(200))], ["A line without an end", pick(run(null))]] });
})();
sheets["shardkey"] = bars(REF, "Which column decides?", "Work of the busiest of four databases on one day. 25% would be perfect", { unit: "%", left: 3.4, rows: [["Day of the order", 100, "hot"], ["Warehouse", 45], ["Customer", 31]] });
sheets["buckets"] = new Sheet(REF, "Many buckets, few databases", "A customer never changes the bucket. Only buckets move", 5.9)
  .box("k", 0.2, 2.2, 2.5, 1.5, "Customer 4957\nalways the same bucket", { icon: "UserCircle", kind: "plain" })
  .zone("64 buckets", 4.6, 0.7, 4.2, 4.9, "mint")
  .box("b1", 5.0, 1.4, 3.4, 0.9, "32 buckets", { kind: "main" }).box("b2", 5.0, 2.6, 3.4, 0.9, "Bucket 36", { kind: "hot" }).box("b3", 5.0, 3.8, 3.4, 0.9, "31 more buckets", { kind: "main" })
  .box("d1", 11.6, 1.2, 3.0, 1.3, "Databases 1 to 4\nstay as they are", { icon: "Database", kind: "dark" })
  .box("d2", 11.6, 3.9, 3.0, 1.3, "Databases 5 to 8\nnew today", { icon: "Database", kind: "hot" })
  .arrow("k>b2", "hash").arrow("b1>d1", "stay", { shift: 0 }).arrow("b2>d2", "move", { kind: "hot" }).arrow("b3>d2", "", { kind: "hot" });
sheets["rehearsal"] = bars(REF, "Pages delivered, step by step", "200 requests per second against one backend that can do 133. Measured on one computer", { unit: "%", left: 5.2, rows: [["As it is today", 54, "hot"], ["+ a limit for the line", 69], ["+ a cache", 100], ["Today, backend down for 3 s", 55, "hot"], ["All protections, down for 3 s", 82]] });
sheets["redesign"] = new Sheet(REF, "What changes", "Three new pieces in orange. The database stays as it is", 6.1)
  .box("u", 0.2, 2.3, 2.1, 1.5, "Customers\n2,000 per second", { icon: "UsersThree", kind: "plain" })
  .box("cdn", 3.7, 0.7, 2.4, 1.4, "CloudFront\npictures and pages", { icon: "Globe", kind: "main" })
  .box("s", 3.7, 2.9, 2.4, 1.5, "Shop\nseveral copies", { icon: "Storefront", kind: "main" })
  .box("ca", 7.8, 0.7, 2.6, 1.4, "Cache\nprices, 95% of all", { icon: "Lightning", kind: "hot" })
  .box("li", 7.8, 2.5, 2.6, 1.4, "Limit\nat most 50 wait", { icon: "Prohibit", kind: "hot" })
  .box("q", 7.8, 4.4, 2.6, 1.4, "Queue\norders", { icon: "Queue", kind: "hot" })
  .box("b", 12.3, 2.5, 2.5, 1.4, "Backend\n2 copies, not 26", { icon: "HardDrives", kind: "main" })
  .box("d", 12.3, 4.7, 2.5, 1.2, "PostgreSQL\none, as before", { icon: "Database", kind: "dark" })
  .arrow("u.right>cdn.left", "").arrow("u.right>s.left", "").arrow("s.right>ca.left", "").arrow("s.right>li.left", "").arrow("s.right>q.left", "")
  .arrow("li>b", "138/s").arrow("q.right>b.left", "").arrow("b>d", "");
sheets["aws"] = new Sheet(REF, "A wave on AWS", "Lab 7.5. No server, and free in the amounts we use", 5.8)
  .box("c", 0.2, 1.3, 2.4, 1.5, "burst.py\n1,000 orders in 20 s", { icon: "TerminalWindow", kind: "plain" })
  .zone("Your AWS account", 4.0, 0.5, 10.9, 5.2, "dash")
  .box("q", 4.6, 1.3, 2.3, 1.5, "Inbox\nSQS", { icon: "Queue", kind: "hot" })
  .box("w", 8.6, 1.3, 2.3, 1.5, "Worker\nLambda, 2 at most", { icon: "Lightning", kind: "main" })
  .box("d", 12.3, 1.3, 2.3, 1.5, "Orders\nDynamoDB", { icon: "Database", kind: "dark" })
  .box("f", 4.6, 4.0, 2.3, 1.4, "Failed\nSQS", { icon: "Warning", kind: "bad" })
  .box("a", 8.6, 4.0, 2.3, 1.4, "Alarm\nCloudWatch", { icon: "Bell", kind: "soft" })
  .box("m", 12.3, 4.0, 2.3, 1.4, "E-mail\nSNS", { icon: "EnvelopeSimple", kind: "soft" })
  .arrow("c>q", "", {}).arrow("q>w", "10 per call").arrow("w>d", "").arrow("q>f", "3 attempts", { dash: true }).arrow("f>a", "").arrow("a>m", "");

const scenes = { cover: s.scene(map({ seed: 17, ground: 700, floor: "CFE3D8" }),
  cloud(520, 170, 1.0), cloud(1120, 120, 0.8), tree(90, 700, 1.1), tree(1510, 705, 1.2),
  // the river and the bridge
  path("M330 900 L330 690 L1270 690 L1270 900Z", "BFDCE8"),
  path("M250 700 Q800 560 1350 700 L1350 800 Q800 660 250 800Z", G), [[380, 250], [675, 250], [970, 250]].map(([x, w], i) => path(`M${x} 900 V${i === 1 ? 800 : 830} Q${x + w / 2} ${i === 1 ? 660 : 700} ${x + w} ${i === 1 ? 800 : 830} V900Z`, "BFDCE8")).join(""), [[250, 130], [630, 45], [925, 45], [1220, 130]].map(([x, w], i) => rect(x, i === 1 || i === 2 ? 720 : 760, w, 180, G, 0)).join(""),
  path("M250 700 Q800 560 1350 700", "none", `stroke="#${G3}" stroke-width="12"`),
  [[420, 810], [540, 860], [715, 800], [800, 850], [1010, 815], [1110, 865]].map(([x, y]) => path(`M${x} ${y} q18 -12 36 0 t36 0`, "none", 'stroke="#FFFFFF" stroke-width="5" stroke-linecap="round"')).join(""),
  // calm on the bridge
  person(640, 652, { s: 0.62, skin: 2, hair: "long", shirt: O, bag: true, left: [-60, -110] }), person(800, 640, { s: 0.62, skin: 3, hair: "short", shirt: "3F88C5" }), person(960, 650, { s: 0.62, skin: 1, hair: "bun", kurta: "B28A00" }),
  // the crowd before it
  person(40, 730, { s: 0.7, skin: 1, hair: "short", shirt: "5B6B7A" }), person(110, 745, { s: 0.7, skin: 4, hair: "curly", shirt: "B28A00" }), person(185, 728, { s: 0.7, skin: 2, hair: "long", dress: "3F88C5" }), person(75, 800, { s: 0.75, skin: 3, hair: "hijab", kurta: G2 }), person(160, 812, { s: 0.75, skin: 2, hair: "short", shirt: W, beard: true }), person(250, 800, { s: 0.75, skin: 1, hair: "bun", shirt: O }), person(120, 880, { s: 0.8, skin: 3, hair: "short", shirt: G3 }), person(220, 884, { s: 0.8, skin: 2, hair: "long", kurta: "5B6B7A" }),
  // the keeper with the sign
  rect(484, 420, 10, 270, INK, 3), rect(410, 312, 158, 116, O, 12), text(489, 356, "AT MOST", 24, INK), text(489, 408, "50", 48, INK),
  person(405, 742, { s: 0.8, skin: 3, hair: "short", shirt: G, vest: O, left: [-95, -200], right: [103, -215] }),
  // the shop on the other side
  rect(1290, 470, 230, 230, W, 8), rect(1390, 580, 60, 120, G, 4), path("M1275 470 h260 l-18 -56 h-224z", O), text(1405, 456, "SALE", 34, INK), rect(1308, 560, 62, 62, MI, 6), rect(1466, 560, 40, 62, MI, 6), flag(1405, 414, 80, G),
  person(1240, 742, { s: 0.7, skin: 2, hair: "long", shirt: "3F88C5", left: [-46, -150], right: [46, -150] }), parcel(1210, 640, 62, 46, "D9A566")) };

const deck = async (d, sheets) => {
  await d.cover("The Scale Question", "Fifty times the traffic, first on paper, then on your laptop, then in the meeting", "Welcome. Before the first slide: how many seconds has a day? Let them guess. About 100,000. This number carries us through the whole module.");
  d.part("The envelope");
  await d.story("“Fifty times, for one day”", { who: "Priya Raman", role: "VP Operations, Meridian Retail", icon: "ShoppingCart", quote: "This year we do Black Friday together with the big brands.", facts: [["CloudArrowUp", "Harish", "“We need Kubernetes.”"], ["Database", "Daniel", "“We need a bigger database.”"], ["Question", "Nobody", "has asked a question yet."]] }, "Ask the group for their first idea. Nearly everybody names a technology. Then go on: system design is arithmetic first, and boxes second.");
  await d.numbers("The numbers on the envelope", [["2,000", "requests per second", "40 on a normal day, times 50."], ["35", "orders per second", "In the busiest minute."], ["98%", "only read", "This changes everything."], ["11 GB", "orders per year", "They fit on a USB stick."]], "Do the calculation on the board with them. 3.46 million divided by 86,400. Then ask: what does 98 percent mean for the design?", { say: "26 servers without a cache, 2 with one" });
  d.part("Crowds");
  await d.chart(sheets["balancer"], [["UsersThree", "Half notice nothing", "The middle is about 48 ms in all four cases."], ["Clock", "1 in 100 waits 77 s", "The slow server gets as much as the others."], ["DiceTwo", "Two choices", "Take two, choose the less busy one."]], "The slow server is the normal case: a loud neighbour, a dying disk, a new version. Ask who has been in a supermarket line that did not move.");
  await d.chart(sheets["ttl"], [["TrendUp", "Better with more people", "Exactly when you need it."], ["Question", "A business question", "May a price be five minutes old?"], ["ShieldCheck", "Never when paying", "There the database decides."]], "50,000 products are 10 MB. All of it fits. The only question is how long an answer may live, and this is for Priya to answer.");
  await d.steps("Ten o’clock, and everybody asks at once", [["Timer", "The entry is too old", "10 seconds are over."], ["UsersThree", "300 people ask", "In the 0.3 seconds before the answer."], ["Database", "300 queries", "All for the same product."], ["UserCircle", "Single flight", "One goes, the others wait for that answer."], ["Lightning", "Stale answers", "Nobody waits. The old price for a moment more."]], "A cache stampede. 897 queries become 3. Add jitter, so that not all entries get old in the same second.", { sub: "A stampede, and two lines of code against it" });
  await d.diagram(sheets["queue"], "202 means: I have it and take care of it. Not: it is done. A queue is a promise, and somebody must keep it. Point at the special cases: without an alarm this is a waste bin.");
  await d.chart(sheets["backlog"], [["Hourglass", "22 minutes", "That is the longest wait with 7 workers."], ["TrendUp", "More when it grows", "25 workers for a few minutes: 2 minutes."], ["Clock", "Watch the age", "“The oldest is 4 minutes old” says more than a number."]], "Work that you did not do does not disappear. The sale is over, and the line stays full for an hour.");
  await d.chart(sheets["shed"], [["Fire", "100% busy, 0 useful", "It works for people who have left."], ["Prohibit", "A friendly no", "“Please try again in a moment.”"], ["ListNumbers", "Agree before", "What do we switch off first?"]], "The restaurant that lets everybody in. Nobody gets food. This is a metastable failure: even when the crowd leaves, the full line stays for a while.");
  await d.compare("The backend is back. What do the clients do?", { icon: "Fire", head: "Again after 0.2 seconds", items: ["100 calls per second become 1,200", "The backend falls over again", "818 clients give up"] }, { icon: "DiceFive", head: "Wait longer, and by chance", items: ["0.4, 0.8, 1.6 seconds …", "A random part keeps them apart", "2,000 screens are back in 18 s, not 952 s"] }, "The storm is home-made. Backoff alone is not enough: those who failed together come back together.");
  d.part("Data");
  await d.chart(sheets["shardkey"], [["CalendarBlank", "By day: one burns", "All orders of today go to one database."], ["UserCircle", "By customer", "Even, and “my orders” asks only one."], ["Prohibit", "Do we need it?", "138 requests per second and 11 GB: no."]], "First the ladder: queries, pool, cache, larger machine, read copy. Sharding is the last step. You must know how it works, and have the courage to leave it out.");
  await d.diagram(sheets["buckets"], "With hash modulo 4, a fifth database moves 80 percent of all data. With buckets, only the needed part moves. During the move new orders are written to both places, then both sides are compared.");
  await d.table("How old may it be?", [["Data", "Age", "Why"], ["Product, picture", "1 hour", "Nobody is harmed"], ["Price on the page", "5 minutes", "When paying, the current one counts"], ["“Only 3 left”", "10 seconds", "A hint, not a promise"], ["Reservation when paying", "0", "One transaction, in one place"], ["My own order", "0 for me", "I have just made it"]], "This table is worth more than any drawing. Make it together with the business, line by line. It tells you what may be cached.", { widths: [4, 2.4, 5.6], sub: "Not the system is right or fast. Each piece of data has its own answer" });
  d.part("Prove it and defend it");
  await d.chart(sheets["rehearsal"], [["Prohibit", "A limit alone", "All orders arrive, with no server more."], ["Lightning", "A cache", "2 ms instead of a second."], ["Queue", "The queue", "Shows its use when the backend is down: 32 of 32 orders."]], "Today: 18 orders accepted, 29 saved. Eleven customers saw an error for an order that exists. Let the group say what these customers do next.");
  await d.diagram(sheets["redesign"], "One picture for the meeting, not forty boxes. Three new pieces. Put your finger on each box and ask: what if it is gone?");
  await d.cards("Four people, four questions", [["ShoppingCart", "Priya", "“How many orders may we lose?” None."], ["Compass", "Daniel", "“Why not simply larger servers?” Because an outage still loses orders."], ["Moon", "Harish", "“We tried a cache in 2019. A disaster.” Ask what happened."], ["CurrencyInr", "Grace", "“And what does it cost in July?”"]], "Play it. Four volunteers, one presenter, five minutes. The best answer is sometimes: I do not know, you will have it by tomorrow noon.", { columns: 2, hot: 2 });
  await d.closing("What to remember", [["Calculator", "Calculate first, then draw"], ["Lightning", "The best request is the one that never arrives"], ["Queue", "A queue helps against a wave, not against a flood"], ["Prohibit", "Say no early, and in a friendly way"], ["Database", "Split the database last"], ["ChatsCircle", "Resistance is information. Ask what happened"]], "Lab 7.1: Numbers before boxes", "Next time: the design document. Tell them that five pages are the maximum, and that alternatives are its heart.");
};
module.exports = { sheets, scenes, deck, book: { mark: "M07", title: "The Scale Question", sub: "Fifty times the traffic for one day, designed on paper, rehearsed on a laptop, defended in a meeting" } };
