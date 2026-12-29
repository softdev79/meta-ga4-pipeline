// Module 12: pictures, slides and handbook. See ../README.md for the language used here.
const { Sheet, talk } = require("../lib/sheet"); const { bars, groups, lines } = require("../lib/chart"); const s = require("../lib/scene");
const REF = "M12|Reliability"; const sheets = {};
const { G, O, INK, SL, MI, W, G2, G3, G4, SUN, rect, circ, path, line, text, map, person, cloud } = s;

sheets["rto-rpo"] = new Sheet(REF, "Two questions, one accident", "RPO looks back: what is lost? RTO looks forward: how long are we away?", 4.8)
  .line([[0.6, 2.4], [14.4, 2.4]], { kind: "plain", end: true })
  .box("b", 1.0, 1.7, 3.0, 1.4, "Last copy\n16:55", { icon: "FloppyDisk", kind: "main" }).box("x", 6.0, 1.7, 3.0, 1.4, "The accident\n17:00", { icon: "Lightning", kind: "hot" }).box("o", 11.0, 1.7, 3.0, 1.4, "Open again\n17:40", { icon: "Door", kind: "main" })
  .line([[2.5, 3.7], [7.4, 3.7]], { kind: "hot", start: true, end: true }).line([[7.6, 3.7], [12.5, 3.7]], { kind: "main", start: true, end: true })
  .text(3.2, 3.95, 4.0, "**RPO**: 5 minutes of orders", { size: 20 }).text(8.4, 3.95, 4.0, "**RTO**: 40 minutes dark", { size: 20 });
sheets["wait-or-lose"] = bars(REF, "Waiting or losing", "Orders per second in our test, and what a power cut destroyed", { unit: "", left: 6.0, rows: [["Next building, no waiting: 0 lost, by luck", 374], ["Next building, waiting: 0 lost, for certain", 315], ["Far away, no waiting: 40 orders lost", 376, "hot"], ["Far away, waiting: 0 lost, but slow", 36]] });
sheets["takeover"] = talk(new Sheet(REF, "Three misses, then the takeover", "1.8 seconds without orders, and most of it is waiting on purpose"), [["c", "Customers", "Users"], ["a", "db-a", "Database", "dark"], ["g", "The guard", "Eye", "hot"], ["b", "db-b", "Database"]],
  [["c>a", "order 2306"], ["=a", "no power", "hot"], ["g>a", "0.5 s: are you there?"], ["g>a", "1.0 s: are you there?"], ["g>a", "1.5 s: are you there?"], ["g>b", "take over!", "hot"], ["c>b", "1.6 s: order 2307, the same key"]], { gap: 0.72, size: 18 });
sheets["diary"] = new Sheet(REF, "A picture and a diary", "Restore beside the shop, never over it. The shop stays open", 5.8)
  .box("p", 0.3, 0.6, 3.6, 1.4, "Last night\n5,000 orders", { icon: "Camera", kind: "main" }).box("d", 5.2, 0.6, 4.0, 1.4, "The diary\neach change since then", { icon: "BookOpen", kind: "soft" }).box("x", 10.8, 0.6, 3.9, 1.4, "DELETE\n10:01:30", { icon: "Trash", kind: "hot" })
  .box("r", 2.6, 3.7, 4.6, 1.5, "A third server\n6,511 orders, one moment before", { icon: "HardDrives", kind: "dark" }).box("s", 10.1, 3.7, 4.6, 1.5, "The open shop\n+ 941 new orders = 7,452", { icon: "Storefront", kind: "main" })
  .arrow("p>d", "").arrow("d>x", "stop before").arrow("p.bottom>r.top", "", { via: [[2.1, 2.85], [4.9, 2.85]] }).arrow("d.bottom>r.top", "", { via: [[7.2, 2.85], [4.9, 2.85]] }).arrow("r>s", "bring back", { kind: "hot" });
sheets["overload"] = groups(REF, "Who gets the emergency power?", "200 requests per second fit in, 400 arrive. Good answers in percent", { unit: "%", left: 4.2, names: ["everybody waits", "short queue", "unimportant ones first out"], rows: [["Pay", [4, 49, 100]], ["Place an order", [4, 49, 100]], ["Look at an order", [3, 50, 90]], ["Look at products", [3, 50, 10]], ["Dashboard", [3, 50, 0]]] });
sheets["four-ways"] = new Sheet(REF, "Four ways, four prices", "What is ready in the second region?", 5.6)
  .box("a", 0.2, 3.2, 3.3, 1.6, "Backups\nback after hours", { icon: "FloppyDisk", kind: "soft" }).box("b", 4.0, 2.3, 3.3, 1.6, "Pilot light\nup to an hour", { icon: "Flame", kind: "soft" }).box("c", 7.8, 1.4, 3.3, 1.6, "Warm standby\nminutes", { icon: "HardDrives", kind: "main" }).box("d", 11.6, 0.5, 3.2, 1.6, "Both active\nseconds", { icon: "Lightning", kind: "hot" })
  .text(0.2, 4.95, 3.3, "nearly nothing", { size: 18, color: SL }).text(4.0, 4.05, 3.3, "a small database runs", { size: 18, color: SL }).text(7.8, 3.15, 3.3, "about a third more", { size: 18, color: SL }).text(11.6, 2.25, 3.2, "double the money, more than double the work", { size: 18, color: SL });
sheets["burn"] = bars(REF, "How fast does the budget burn?", "Hours until the budget of a whole month is empty. The promise is 99.9%", { unit: "h", left: 5.0, rows: [["Everything dead", 0.7, "hot"], ["Every 10th request fails", 7, "hot"], ["Every 100th", 72], ["One in a thousand", 720]] });
sheets["gameday"] = new Sheet(REF, "A sentence, a hammer, a clock", "A game day is an experiment, and the last step is the one that counts", 5.2)
  .box("s", 0.2, 0.7, 3.3, 1.5, "“We believe …”\nwith a number", { icon: "ChatText", kind: "main" }).box("h", 4.4, 0.7, 2.6, 1.5, "Break\none thing", { icon: "Hammer", kind: "hot" }).box("c", 7.9, 0.7, 2.8, 1.5, "Watch\nas a customer", { icon: "Timer", kind: "main" }).box("w", 11.6, 0.7, 3.2, 1.5, "Compare\nsurprised?", { icon: "Scales", kind: "main" })
  .box("r", 7.6, 3.4, 3.4, 1.4, "Repair\nthe two worst", { icon: "Wrench", kind: "dark" })
  .arrow("s>h", "").arrow("h>c", "").arrow("c>w", "").arrow("w.bottom>r.right", "yes").arrow("r.left>h.bottom", "the same again", { dash: true });
sheets["after"] = new Sheet(REF, "From accident to repair", "Two spans tell you where to work. Often the first one is longer", 5.4)
  .box("b", 0.2, 0.7, 2.7, 1.3, "It begins\n21:10", { icon: "Lightning", kind: "hot" }).box("n", 6.1, 0.7, 2.7, 1.3, "Noticed\n21:31", { icon: "Bell", kind: "main" }).box("o", 12.0, 0.7, 2.8, 1.3, "Over\n21:44", { icon: "CheckCircle", kind: "main" })
  .arrow("b>n", "21 minutes", { kind: "hot" }).arrow("n>o", "13 minutes", { kind: "main" })
  .box("a", 2.4, 3.4, 4.3, 1.4, "Better alarms\nfewer, and closer to the customer", { icon: "Eye", kind: "soft" }).box("r", 8.3, 3.4, 4.3, 1.4, "Better runbooks\nand a faster way back", { icon: "BookOpen", kind: "soft" })
  .text(3.4, 2.65, 3.4, "makes this shorter", { size: 18, color: SL }).text(9.3, 2.65, 3.4, "makes this shorter", { size: 18, color: SL });

// two lighthouses in a storm
const tower = (x, y, h, c, lit) => path(`M${x - 46} ${y} L${x - 28} ${y - h} L${x + 28} ${y - h} L${x + 46} ${y} Z`, W) + [0.12, 0.42, 0.72].map((f) => { const w1 = 46 - 18 * f, w2 = 46 - 18 * (f + 0.15); return path(`M${x - w1} ${y - h * f} L${x - w2} ${y - h * (f + 0.15)} L${x + w2} ${y - h * (f + 0.15)} L${x + w1} ${y - h * f} Z`, c); }).join("")
  + rect(x - 38, y - h - 12, 76, 14, INK, 3) + rect(x - 24, y - h - 58, 48, 48, lit ? SUN : "7A8894", 4) + path(`M${x - 34} ${y - h - 56} L${x} ${y - h - 92} L${x + 34} ${y - h - 56} Z`, c) + rect(x - 11, y - 44, 22, 44, INK, 8);
const beam = (x, y, x2, y2, y3) => path(`M${x} ${y} L${x2} ${y2} L${x2} ${y3} Z`, SUN, 'opacity="0.32"');
const wave = (y, c, seed) => { let d = `M0 900 L0 ${y}`; for (let i = 0; i < 9; i++) d += ` q 45 ${-34 - (i * seed) % 17} 90 0 t 90 0`; return path(d + " L1700 900 Z", c); };
const rain = Array.from({ length: 70 }, (_, i) => { const x = (i * 233) % 1620, y = (i * 137) % 620; return line([[x, y], [x - 14, y + 40]], "6E8AA0", 2.5); }).join("");
const scenes = { cover: s.scene(rect(0, 0, 1600, 900, "2C4A63", 0), rain,
  [[260, 90, 1.7], [820, 60, 1.9], [1330, 110, 1.6]].map(([x, y, k]) => s.at(0, 0, cloud(x, y, k).replaceAll("FFFFFF", "49657C").replaceAll("ffffff", "49657C"))).join(""),
  path("M748 170 L700 268 L738 268 L706 356 L796 240 L752 240 L786 170 Z", SUN),
  beam(1110, 291, -20, 226, 470), wave(610, "35607A", 5),
  path("M430 720 Q520 600 640 612 Q760 620 800 720 Z", "22323F"), tower(610, 628, 260, G, false),
  path("M940 740 Q1020 590 1120 600 Q1240 610 1290 740 Z", "22323F"), tower(1110, 616, 290, O, true),
  wave(690, "2F6F8A", 7),
  s.at(840, 700, path("M-95 0 L95 0 L68 42 L-66 42 Z", O) + rect(-36, -40, 66, 40, W, 4) + rect(-24, -30, 18, 16, INK, 3) + rect(4, -30, 18, 16, INK, 3) + rect(34, -66, 6, 66, INK) + path("M40 -66 L74 -56 L40 -44 Z", SUN), 1, -7),
  wave(760, "1F556E", 3), wave(835, "17445A", 6),
  person(1205, 640, { s: 0.42, skin: 2, hair: "short", shirt: SUN, pants: INK, left: [-60, -240], right: [58, -160] })) };

const deck = async (d, sheets) => {
  await d.cover("Making It Bulletproof", "Reliability, high availability and disaster recovery", "One lighthouse is dark, the other one shines. The ship gets home. That is the whole module in one picture.");
  d.part("The promise");
  await d.story("“It must never go down”", { who: "Priya Raman", role: "VP Operations, sponsor", icon: "UserCircle", quote: "It must never go down. What does that cost?", facts: [["Question", "Ask back", "What happens after five minutes? After an hour? After a day?"], ["Clock", "Two numbers", "How long away, and how much may be lost."], ["Coins", "A price for each nine", "Every further nine costs several times more."]] }, "Let the class answer Priya. Whoever says yes has lost.");
  await d.diagram(sheets["rto-rpo"], "RTO is patience, RPO is lost orders. Ask for both numbers for the copilot: they are very different from those for orders.");
  await d.table("A chain is weaker than its links", [["Our shop", "Works", "Away per year"], ["One server, one database, we wait for the partner", "98.397%", "5.9 days"], ["Two servers", "99.381%", "54 hours"], ["Two servers, two databases", "99.480%", "46 hours"], ["And we do not wait for the partner", "99.980%", "106 minutes"]], "The biggest step is a decision about design, not a machine. Numbers from python -m sums chain, with example values.", { widths: [6.6, 2.3, 2.6], sub: "The last step costs no machine at all" });
  d.part("Copies");
  await d.chart(sheets["wait-or-lose"], [["Buildings", "Inside a region", "Wait for the copy. It costs 4 milliseconds."], ["GlobeHemisphereEast", "Between regions", "Waiting makes you ten times slower."], ["Lightning", "40 customers", "had a confirmation, and nobody knew them."]], "Zero lost in the first line was luck, in the second line it is a promise. The limit is the speed of light.");
  await d.diagram(sheets["takeover"], "Silence is not death. Three misses protect from a hiccup. And the customer sends the same key again, so there is never a double order.");
  await d.steps("Two bosses", [["Power", "It comes back", "db-a does not know that it is not the boss any more."], ["ArrowsSplit", "Both take orders", "41 only here, 1,162 only there."], ["Prohibit", "Stop the old one", "First of all, at once."], ["FloppyDisk", "Save the 41", "In a file, for a person to look at."], ["ArrowsClockwise", "Then repair", "Turn it back and let it follow."]], "This is split brain. Whoever repairs first and saves later has deleted 41 orders without knowing it.", { sub: "The order of the steps decides about 41 customers" });
  await d.diagram(sheets["diary"], "A copy repeats a DELETE within half a second. Only a backup knows yesterday. Tell the story of GitLab 2017: five ways of backing up, none worked.");
  d.part("Bad weather");
  await d.chart(sheets["overload"], [["Queue", "Everybody waits", "Nearly nobody gets an answer."], ["Clock", "“Later”, at once", "Half of them are served well."], ["ListNumbers", "A list", "All payments get through."]], "The first bar is the surprise. The server works for people who have already left. The list is made with the client on a quiet day.");
  await d.diagram(sheets["four-ways"], "20 October 2025: us-east-1 was in trouble for most of a day. Ask: which way would you take for the copilot?");
  await d.compare("The last ten pieces, two regions", { icon: "Warning", head: "One shelf for both", items: ["Each looks at its own copy", "News need one second", "20 sold, 10 were there", "The last writer wins, silently"] }, { icon: "House", head: "Each thing has one home", items: ["A shelf for each region", "5 + 5 = 10", "Numbers made from the order itself", "The app tries again, same key"] }, "Being active in two regions is not a switch. It changes the rules of the business.");
  d.part("People");
  await d.chart(sheets["burn"], [["PhoneCall", "Fast fire", "Wake somebody up."], ["Ticket", "Slow fire", "A ticket for the morning."], ["Moon", "One in a thousand", "Exactly as planned. Sleep."]], "11,204 unread alarm mails. A rule that calls 44 times, 37 of them for nothing, has trained everybody to ignore it.");
  await d.diagram(sheets["gameday"], "Read the rules aloud: healthy first, one change, a way back, a limit of two minutes, everybody knows about it.");
  await d.numbers("The surprise of our game day", [["20 s", "line cut", "to the database, on purpose."], ["45 s", "dark", "in the first try. Nobody had expected it."], ["20.6 s", "dark", "after one small repair."]], "The backend gave up at the start, and Kubernetes waited longer after each failure. Each part alone was right.", { say: "Nobody would have found this by reading" });
  await d.diagram(sheets["after"], "Not who, but how was it possible? The example in the templates: nobody could pay for 34 minutes, because of a certificate.");
  await d.closing("What to remember", [["Handshake", "Promise numbers, never “never”"], ["Copy", "A copy is not a backup"], ["Prohibit", "Cut off the old boss first"], ["ListNumbers", "Decide on a quiet day what goes first"], ["Bell", "An alarm for nothing is a bug"], ["CalendarCheck", "A number with a date is a fact"]], "Lab 12.1: A promise in numbers", "Labs 12.1 to 12.4 need no account. The game day is best with three or four people.");
};
module.exports = { sheets, scenes, deck, book: { mark: "M12", title: "Making It Bulletproof", sub: "Reliability, high availability and disaster recovery" } };
