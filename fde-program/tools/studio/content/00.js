// Start here: pictures, slides and handbook. See ../README.md for the language used here.
const { Sheet } = require("../lib/sheet"); const { bars } = require("../lib/chart"); const s = require("../lib/scene");
const REF = "FDE|Start here"; const sheets = {};
const { G, O, INK, SL, MI, W, G2, G3, G4, SUN, BOX, BOX2, rect, circ, path, line, text, at, person, tree, cloud, flag } = s;

const map = new Sheet(REF, "The map", "Fourteen modules, one client, and at the end a new one", 6.2);
[["1", "Launchpad", "ClipboardText"], ["2", "Pipeline", "Pipe"], ["3", "Backend", "ShoppingCart"], ["4", "Dashboard", "Monitor"], ["5", "Answers (RAG)", "Books"], ["6", "Agents", "Robot"], ["7", "System design", "TrendUp"],
  ["8", "AI for a company", "Brain"], ["9", "Linux, networks", "Terminal"], ["10", "Kubernetes", "Package"], ["11", "AWS, Terraform", "CloudArrowUp"], ["12", "Reliability", "Lifebuoy"], ["13", "Security", "ShieldCheck"], ["14", "Capstone", "Flag"]]
  .forEach(([n, name, icon], i) => { const row = Math.floor(i / 5), col = row === 1 ? 4 - (i % 5) : i % 5; map.box(`m${n}`, 0.1 + col * 3.02, 0.4 + row * 2.0, 2.6, 1.2, `Module ${n}\n${name}`, { icon, kind: n === "14" ? "hot" : i < 10 ? "main" : "dark" }); });
for (let i = 1; i < 14; i++) map.arrow(`m${i}>m${i + 1}`, "");
map.text(12.4, 4.6, 2.5, "Green: core\nBlue and orange: elective", { size: 20 });
sheets["map"] = map;
sheets["loop"] = new Sheet(REF, "The loop", "In every module, and in the end in five days", 5.4)
  .box("a", 0.6, 0.4, 3.6, 1.3, "Discovery\nask and look", { icon: "Ear", kind: "main" }).box("b", 5.7, 0.4, 3.6, 1.3, "Design\ndecide on paper", { icon: "PencilRuler", kind: "main" }).box("c", 10.8, 0.4, 3.6, 1.3, "Build\nwith tests", { icon: "Hammer", kind: "main" })
  .box("d", 10.8, 3.3, 3.6, 1.3, "Deploy\nbring it out", { icon: "RocketLaunch", kind: "main" }).box("e", 5.7, 3.3, 3.6, 1.3, "Present\nshow it", { icon: "Presentation", kind: "main" }).box("f", 0.6, 3.3, 3.6, 1.3, "Records\nwrite it down", { icon: "NotePencil", kind: "hot" })
  .arrow("a>b", "").arrow("b>c", "").arrow("c>d", "").arrow("d>e", "").arrow("e>f", "").arrow("f>a", "what we learned", { dash: true });
const primer = new Sheet(REF, "Ten days", "From the first command to a tested program on GitHub", 5.0);
[["Terminal", "Terminal"], ["Files", "FileText"], ["Python", "Code"], ["if, for", "GitFork"], ["Functions", "PuzzlePiece"], ["Git", "GitBranch"], ["HTTP, JSON", "Globe"], ["The report", "ChartBar"], ["Tests", "CheckCircle"], ["Show it", "Presentation"]]
  .forEach(([name, icon], i) => primer.box(`d${i}`, 0.1 + (i % 5) * 3.02, 0.5 + Math.floor(i / 5) * 2.2, 2.6, 1.3, `Day ${i + 1}\n${name}`, { icon, kind: i === 9 ? "hot" : i > 4 ? "main" : "soft" }));
for (const i of [0, 1, 2, 3, 5, 6, 7, 8]) primer.arrow(`d${i}>d${i + 1}`, "");
sheets["primer"] = primer;
sheets["account"] = new Sheet(REF, "Four locks", "What an account needs before the first lab", 4.8)
  .box("a", 0.1, 0.8, 3.3, 1.5, "Root user\nstrong lock, drawer", { icon: "LockKey", kind: "dark" }).box("b", 3.95, 0.8, 3.3, 1.5, "Your daily user\nwith its own MFA", { icon: "UserCircle", kind: "main" }).box("c", 7.8, 0.8, 3.3, 1.5, "A budget\nmail at 50 %", { icon: "BellRinging", kind: "hot" }).box("d", 11.65, 0.8, 3.3, 1.5, "No access keys\naws login instead", { icon: "Key", kind: "main" })
  .arrow("a>b", "").arrow("b>c", "").arrow("c>d", "").text(0.1, 2.8, 14.5, "And after each lab: **stack.sh down**, then **leftovers.py**", { size: 24 });
sheets["workbench"] = new Sheet(REF, "The workbench", "A Linux computer in the cloud without an open door", 5.2)
  .box("you", 0.2, 1.6, 3.2, 1.5, "Your computer\nonly a browser", { icon: "Laptop", kind: "main" }).box("sm", 5.6, 1.6, 3.4, 1.5, "Session Manager\nchecks who you are", { icon: "IdentificationBadge", kind: "soft" })
  .zone("Your AWS account", 10.6, 0.4, 4.2, 4.0, "mint").box("wb", 10.9, 1.6, 3.6, 1.5, "Workbench\nDocker, Python, Node", { icon: "Desktop", kind: "main" })
  .arrow("you>sm", "sign in").arrow("wb>sm", "", {}).text(10.9, 3.4, 3.8, "It calls out. Nobody can call in", { size: 20 }).text(5.6, 3.4, 4.2, "Off after 45 quiet minutes", { size: 20 });
sheets["costs"] = bars(REF, "What it costs", "Typical cost in USD, all other labs together stay below 0.60", { unit: "USD", left: 5.2, rows: [["Meridian live (11.4 to 11.6)", 1.2], ["Kubernetes by Amazon, optional", 0.8], ["Restore (12.6)", 0.4], ["Harbour on AWS (10.6)", 0.3], ["Forgotten: a big server, 1 month", 74, "hot"]] });
sheets["meridian"] = new Sheet(REF, "Meridian Retail", "42 stores, 3 warehouses, one locked room", 5.8)
  .box("c", 0.2, 2.0, 3.0, 1.4, "Customers\n20,000 orders a day", { icon: "Users", kind: "plain" }).box("db", 6.0, 2.0, 3.4, 1.4, "MRDSQL01\nPune, since 2014", { icon: "Database", kind: "bad" })
  .box("a", 11.4, 0.2, 3.4, 1.3, "Bengaluru\nnearly half", { icon: "Warehouse", kind: "main" }).box("b", 11.4, 2.05, 3.4, 1.3, "Bhiwandi\nthe hectic one", { icon: "Warehouse", kind: "main" }).box("g", 11.4, 3.9, 3.4, 1.3, "Gurugram\nthe north", { icon: "Warehouse", kind: "main" })
  .arrow("c>db", "orders").arrow("db.right>a.left", "").arrow("db>b", "").arrow("db.right>g.left", "").text(6.0, 3.7, 4.2, "A list, exported in the morning. At noon it is wrong", { size: 20 });
const plan = new Sheet(REF, "Seventeen months", "Weeks for each module, ten hours a week", 5.6); const weeks = [5, 5, 7, 4, 4, 5, 5, 4, 4, 5, 9, 4, 3, 4];
{ let x = 0.1, row = 0; const half = 34; let sum = 0; weeks.forEach((w, i) => { if (sum >= half && row === 0) { row = 1; x = 0.1; } const width = w * 0.42; plan.box(`w${i}`, x, 0.9 + row * 2.2, width - 0.12, 1.2, `${i + 1}`, { kind: i === 13 ? "hot" : i > 9 ? "dark" : "main" }); x += width; sum += w; }); }
plan.text(0.1, 0.35, 9, "Months 1 to 8: Modules 1 to 7", { size: 20 }).text(0.1, 2.55, 9, "Months 9 to 17: Modules 8 to 14", { size: 20 }).text(0.1, 4.6, 14.5, "Wide box: many weeks. Green: core. Blue: elective. Orange: capstone", { size: 20 });
sheets["plan"] = plan;

const scenes = { cover: s.scene(rect(0, 0, 1600, 900, "CFE9F2"), circ(1290, 160, 70, SUN), cloud(330, 150, 1.0), cloud(820, 120, 0.8),
  path("M0 560 L260 330 L470 500 L760 240 L1010 470 L1250 300 L1600 520 L1600 900 L0 900 Z", "9CC9C0"), path("M760 240 L838 314 L768 336 L694 300 Z M260 330 L322 384 L262 398 L206 376 Z M1250 300 L1318 344 L1252 362 L1196 338 Z", W),
  path("M0 900 L0 640 Q380 520 800 580 T1600 600 L1600 900 Z", G2), path("M0 900 L0 760 Q420 670 800 720 T1600 720 L1600 900 Z", G),
  path("M560 900 Q640 800 860 770 T1010 640 T880 560 T800 420", "none", 'stroke="#F6E3B4" stroke-width="34" stroke-linecap="round" stroke-linejoin="round"'), path("M783 424 Q776 380 766 334 L776 334 Q800 380 817 420 Z", "F6E3B4"), flag(768, 262, 90, O),
  // the signpost
  rect(1056, 470, 18, 330, BOX2), path("M940 486 h230 l34 32 l-34 32 h-230 z", W), text(1066, 529, "MERIDIAN", 32, G), path("M1190 572 h-220 l-34 32 l34 32 h220 z", O), text(1076, 615, "17 MONTHS", 30, INK),
  person(640, 800, { s: 1.0, skin: 2, hair: "bun", shirt: O, pants: INK, bag: true, right: [84, -250], left: [-56, -130] }), person(480, 820, { s: 1.0, skin: 4, hair: "short", shirt: "3F88C5", pants: INK, bag: true, left: [-58, -130], right: [58, -130] }),
  tree(170, 760, 1.2), tree(300, 800, 0.9), tree(1400, 770, 1.2), tree(1500, 810, 0.9)) };

const deck = async (d, sheets) => {
  await d.cover("Become a Forward Deployed Engineer", "Fourteen modules, one client, one free account", "Welcome. Ask everybody: who are you, and what do you want to be able to do in 17 months? Write it down and keep it. You will read it aloud again at the end.");
  d.part("The job");
  await d.cards("What does an FDE do?", [["Ear", "Listens", "Finds the problem behind the wish."], ["Hammer", "Builds", "Real software, at the client."], ["Users", "Stays", "Until people use it."], ["ArrowsClockwise", "Brings back", "What the product has to learn."]], "Half engineer, half detective. Ask the group: which of these four can you already do? Which one scares you?", { columns: 2, hot: 0 });
  await d.diagram(sheets["loop"], "Six steps. Each module goes through all of them. Beginners like to skip the first and the last.");
  d.part("The client");
  await d.diagram(sheets["meridian"], "The company is invented, the problems are not. The list that is wrong at noon is the reason why everything begins.");
  await d.cards("The people you will meet", [["ChartLineUp", "Priya, operations", "“Late orders have to stop.”"], ["Key", "Harish, infrastructure", "“Nobody goes in there.”"], ["Package", "Arjun, warehouse", "Knows how it really works."], ["Headset", "Sofia, support", "Asks the best questions."], ["ShieldCheck", "Meera, security", "Has a green pen."], ["Receipt", "Grace, finance", "Finds the one wrong number."]], "Daniel, the CTO, is missing here. He has ten minutes. Read one line of each person aloud with a different voice.", { columns: 3 });
  d.part("The way");
  await d.diagram(sheets["map"], "Green is the core, blue is elective. Module 14 is a new client, to prove that it works without us.");
  await d.numbers("In numbers", [["127", "lessons", "of about ten minutes"], ["73", "labs", "54 of them without any account"], ["14", "projects", "without a solution in a folder"], ["3 – 5", "USD", "for all AWS labs together, from the credits"]], "Ten hours a week for 17 months. Ask everybody to write these hours into the calendar now, not at home.", {});
  await d.diagram(sheets["primer"], "Only for people who have never programmed. Ten days. The most important lesson: errors are normal, and one reads the last line first.");
  await d.compare("When do you open the AWS account?", { icon: "HourglassLow", head: "Today", items: ["The Free plan ends after 6 months", "The program takes 17", "The expensive modules come last", "Then you pay a few dollars"] }, { icon: "CalendarCheck", head: "At Module 11", items: ["Modules 1 to 10 run at home", "Do ten small AWS labs then", "Modules 11 to 14 fit into 6 months", "Nothing from your own pocket"] }, "Both ways are fine. If somebody wants AWS from the beginning, all labs together cost 3 to 5 USD.");
  await d.diagram(sheets["account"], "Root goes into the drawer. A budget only wakes you, it does not stop anything. Warn: no AWS Organizations on the Free plan, the credits would be gone.");
  await d.chart(sheets["costs"], [["Moon", "Forgetting costs", "Not the labs."], ["Trash", "Same evening", "stack.sh down, leftovers.py."], ["Timer", "Seat belts", "Big servers switch off after four hours."]], "The orange bar is what a forgotten server costs in a month. The labs are the short ones.");
  await d.steps("How you learn here", [["BookOpen", "Read", "Ten minutes."], ["Hammer", "Do", "Type it yourself."], ["Lightning", "Break", "On purpose."], ["ChatText", "Explain", "To somebody."], ["GitBranch", "Keep", "In Git."]], "45 minutes alone, then ask. AI is allowed, copying is not: you must be able to explain each line.", { sub: "Breaking things is part of it" });
  await d.closing("Before next week", [["CalendarCheck", "Ten hours are in your calendar"], ["Laptop", "Python and Git are installed"], ["GitBranch", "You have your own copy of the repository"], ["Users", "You have two people to learn with"], ["NotePencil", "You have written down why you do this"]], "Module 1: The FDE Launchpad, or the primer", "Form groups of three to five today. Groups are the best protection against giving up.");
};
module.exports = { sheets, scenes, deck, book: { mark: "FDE", title: "Start Here", sub: "Your computer, the primer, your account, your client, your plan" } };
