const { Sheet } = require("../lib/sheet");
const { bars } = require("../lib/chart");
const s = require("../lib/scene");
const REF = "M01|The FDE Launchpad";
const sheets = {};

sheets["fde-loop"] = new Sheet(REF, "The loop of a Forward Deployed Engineer", "You walk it once per project, and many small times in between")
  .box("disc", 0.2, 0.2, 4.2, 1.55, "Discovery\nWhat hurts, whom,\nand what does it cost?", { icon: "MagnifyingGlass", kind: "main", size: 25 })
  .box("des", 5.4, 0.2, 4.2, 1.55, "Design\nThe smallest plan that\nremoves the pain", { icon: "PencilRuler", kind: "main", size: 25 })
  .box("build", 10.6, 0.2, 4.2, 1.55, "Build\nWorking software in\nsmall steps", { icon: "Hammer", kind: "main", size: 25 })
  .box("dep", 10.6, 3.6, 4.2, 1.55, "Deploy\nReal users, real data,\na way back", { icon: "RocketLaunch", kind: "main", size: 25 })
  .box("pres", 5.4, 3.6, 4.2, 1.55, "Present\nShow what changed,\nin their words", { icon: "PresentationChart", kind: "main", size: 25 })
  .box("rec", 0.2, 3.6, 4.2, 1.55, "Records\nWrite it down for the\nnext person and team", { icon: "Notebook", kind: "hot", size: 25 })
  .arrow("disc>des").arrow("des>build").arrow("build>dep").arrow("dep>pres").arrow("pres>rec").arrow("rec>disc", "the next problem", { kind: "hot" });

sheets["ask-behind-the-ask"] = new Sheet(REF, "The ask behind the ask", "Every wish is a solution that somebody imagined. Go four steps back", 5.4)
  .box("a", 0, 0.1, 6.6, 1, "What they say\n\"We need an app for the parents.\"", { icon: "ChatCircleText", kind: "soft" })
  .box("b", 0, 1.5, 6.6, 1, "What happens\nEvery morning 200 parents call the office.", { icon: "PhoneCall", kind: "plain" })
  .box("c", 0, 2.9, 6.6, 1, "What they ask\n\"Is the school bus late?\"", { icon: "Bus", kind: "plain" })
  .box("d", 0, 4.3, 6.6, 1, "Why\nThe driver knows it. Nobody tells the parents.", { icon: "Lightbulb", kind: "hot" })
  .arrow("a>b", "", { kind: "main" }).arrow("b>c", "", { kind: "main" }).arrow("c>d", "", { kind: "main" })
  .text(7.3, 0.35, 7.6, "**\"What happens on a normal day?\"**", { size: 24 })
  .text(7.3, 1.75, 7.6, "**\"Tell me about the last call.\"**", { size: 24 })
  .text(7.3, 3.15, 7.6, "**\"Who knows the answer before the parents do?\"**", { size: 24 })
  .text(7.3, 4.42, 7.6, "One text message from the driver solves it.\nTwo weeks of work, not eight months.", { size: 24, color: "0B5D45" });

sheets["four-papers"] = new Sheet(REF, "Four papers, one page each", "Each one answers a question that somebody will ask you later", 5.3)
  .box("survey", 0, 0.4, 3.4, 2.1, "Site survey\nWhat is here?\nSystems, people, rules,\nquiet hours", { icon: "Binoculars", top: true, kind: "soft" })
  .box("prd", 3.87, 0.4, 3.4, 2.1, "PRD-lite\nWhich problem, for whom?\nHow do we know that it\nis solved?", { icon: "Target", top: true, kind: "soft" })
  .box("sow", 7.73, 0.4, 3.4, 2.1, "SOW\nWho does what until when?\nWhat is not included?", { icon: "Handshake", top: true, kind: "soft" })
  .box("adr", 11.6, 0.4, 3.4, 2.1, "ADR\nWhy did we decide it\nthis way?", { icon: "GitFork", top: true, kind: "soft" })
  .arrow("survey>prd", "", { kind: "main" }).arrow("prd>sow", "", { kind: "main" }).arrow("sow>adr", "", { kind: "main" })
  .text(0, 2.75, 3.4, "**Day 1 to 3**\nfor you and your team", { align: "center" }).text(3.87, 2.75, 3.4, "**Day 4**\nfor the sponsor", { align: "center" })
  .text(7.73, 2.75, 3.4, "**Day 5**\nfor both sides to sign", { align: "center" }).text(11.6, 2.75, 3.4, "**Every time you decide**\nfor engineers, next year", { align: "center" })
  .box("later", 0, 4.05, 15, 1, "\"But you said it would also show the stock of all shops.\"\nThe paper from day 5 answers for you, friendly and without a fight.", { icon: "ChatsCircle", kind: "hot" });

sheets["query-order"] = new Sheet(REF, "The order in which a query works", "You write SELECT first. The database reads it nearly last", 4.7);
[["FROM, JOIN", "take the tables", "Table"], ["WHERE", "throw away rows", "Funnel"], ["GROUP BY", "make piles", "Stack"], ["HAVING", "throw away piles", "Trash"], ["SELECT", "choose the columns", "Columns"], ["ORDER BY", "sort", "SortAscending"], ["LIMIT", "cut the list", "Scissors"]].forEach(([head, text, icon], i) => {
  sheets["query-order"].box(`q${i}`, i * 2.16, 0.6, 2.0, 1.75, `${head}\n${text}`, { icon, top: true, kind: i === 4 ? "hot" : i < 4 ? "main" : "soft", size: 21 }).num(i + 1, i * 2.16 + 1.0, 0.6, i === 4 ? "dark" : "hot");
});
sheets["query-order"].text(0, 2.95, 15, "That is why `WHERE COUNT(*) > 5` is an error: at step 2 there are no piles to count. Use `HAVING` at step 4.", { size: 24 })
  .text(0, 3.65, 15, "And why a name that you give in SELECT works in ORDER BY, but not in WHERE.", { size: 24 });

sheets["joins"] = new Sheet(REF, "JOIN and LEFT JOIN", "The only question is: what happens to a row that finds no partner?", 5.9)
  .zone("customers", 0, 0, 3.6, 2.9, "white").zone("orders", 0, 3.2, 3.6, 2.6, "white")
  .box("c1", 0.25, 0.55, 3.1, 0.62, "1 Asha", { kind: "soft", align: "left" }).box("c2", 0.25, 1.3, 3.1, 0.62, "2 Ravi", { kind: "soft", align: "left" }).box("c3", 0.25, 2.05, 3.1, 0.62, "3 Neha", { kind: "hot", align: "left" })
  .box("o1", 0.25, 3.75, 3.1, 0.62, "order 71, customer 1", { kind: "plain", align: "left", size: 21 }).box("o2", 0.25, 4.45, 3.1, 0.62, "order 72, customer 1", { kind: "plain", align: "left", size: 21 }).box("o3", 0.25, 5.1, 3.1, 0.55, "order 73, customer 2", { kind: "plain", align: "left", size: 21 })
  .zone("JOIN: only pairs", 5.0, 0, 4.5, 3.6, "soft").box("j1", 5.3, 0.65, 3.9, 0.62, "Asha 71", { kind: "plain", align: "left" }).box("j2", 5.3, 1.4, 3.9, 0.62, "Asha 72", { kind: "plain", align: "left" }).box("j3", 5.3, 2.15, 3.9, 0.62, "Ravi 73", { kind: "plain", align: "left" }).text(5.3, 2.98, 4, "Neha is gone. 3 rows", { size: 22 })
  .zone("LEFT JOIN: every customer", 10.2, 0, 4.8, 3.6, "soft").box("l1", 10.5, 0.55, 4.2, 0.55, "Asha 71", { kind: "plain", align: "left" }).box("l2", 10.5, 1.17, 4.2, 0.55, "Asha 72", { kind: "plain", align: "left" }).box("l3", 10.5, 1.79, 4.2, 0.55, "Ravi 73", { kind: "plain", align: "left" }).box("l4", 10.5, 2.41, 4.2, 0.55, "Neha NULL", { kind: "hot", align: "left" }).text(10.5, 3.08, 4.3, "Neha stays. 4 rows", { size: 22 })
  .text(5.0, 4.0, 10, "**Who never ordered?** LEFT JOIN, then keep the rows with NULL:", { size: 24 })
  .box("sql", 5.0, 4.55, 10, 1.1, "`FROM customers c LEFT JOIN orders o ON o.customer_id = c.customer_id`\n`WHERE o.order_id IS NULL`", { kind: "dark", align: "left", size: 21, even: true });

sheets["fan-out"] = new Sheet(REF, "The fan-out trap", "One order with three toys becomes three rows. Its total is counted three times", 5.5)
  .box("o", 0, 1.35, 3.6, 1.3, "Order 100,412\ntotal 1,000 rupees", { icon: "Receipt", kind: "main" })
  .box("i1", 5.2, 0.2, 3.2, 0.9, "Teddy", { icon: "Gift", kind: "soft" }).box("i2", 5.2, 1.55, 3.2, 0.9, "Puzzle", { icon: "PuzzlePiece", kind: "soft" }).box("i3", 5.2, 2.9, 3.2, 0.9, "Kite", { icon: "Wind", kind: "soft" })
  .arrow("o>i1.left").arrow("o>i2.left").arrow("o>i3.left")
  .text(9.2, 0.42, 3, "total 1,000", { size: 24 }).text(9.2, 1.77, 3, "total 1,000", { size: 24 }).text(9.2, 3.12, 3, "total 1,000", { size: 24 })
  .box("sum", 11.8, 1.35, 3.2, 1.3, "SUM = 3,000\nwrong", { icon: "Warning", kind: "hot" })
  .line([[11.1, 0.6], [11.4, 0.6], [11.4, 3.3], [11.1, 3.3]], { kind: "hot" })
  .box("real", 0, 4.4, 15, 1, "In our data: 33.5 million rupees with the trap, 28.1 million without it\nFind the order numbers first (`IN` or `EXISTS`), then add up each order once", { icon: "Scales", kind: "plain" });

sheets["window"] = new Sheet(REF, "GROUP BY folds, a window looks over the fence", "Both add up the same numbers. Only one of them keeps your rows", 5.2)
  .zone("Rows", 0, 0, 4, 4.6, "white");
[["1 Nov", 410], ["2 Nov", 395], ["3 Nov", 402], ["4 Nov", 420]].forEach(([d, n], i) => sheets["window"].box(`r${i}`, 0.3, 0.65 + i * 0.95, 3.4, 0.72, `${d}  ${n}`, { kind: "soft" }));
sheets["window"].zone("SUM(n)  with GROUP BY", 5.5, 0, 4, 4.6, "white").box("g", 5.8, 1.95, 3.4, 0.95, "1,627", { kind: "main", size: 30 }).text(5.8, 3.25, 3.4, "one row is left", { align: "center" });
sheets["window"].zone("SUM(n) OVER (ORDER BY day)", 11, 0, 4, 4.6, "white");
[["1 Nov", 410], ["2 Nov", 805], ["3 Nov", "1,207"], ["4 Nov", "1,627"]].forEach(([d, n], i) => sheets["window"].box(`w${i}`, 11.3, 0.65 + i * 0.95, 3.4, 0.72, `${d}  ${n}`, { kind: i === 3 ? "hot" : "soft" }));
sheets["window"].line([[4.15, 2.43], [5.35, 2.43]], { kind: "main", end: true }).line([[4.15, 0.95], [4.7, 0.95], [4.7, -0.12], [10.2, -0.12], [10.2, 0.95], [10.85, 0.95]], { kind: "main", end: true });

sheets["core-schema"] = new Sheet(REF, "Meridian's clean core: six tables", "The arrows are foreign keys. The database checks them, so no order can point to nobody")
  .box("customers", 0, 0, 4.3, 2.0, "customers\nname, e-mail, phone, birthday\n**all private data in one table**", { icon: "Users", kind: "hot" })
  .box("orders", 5.6, 0, 4.3, 2.0, "orders\nstatus, payment_method,\n**total_paise**, ordered_at", { icon: "Receipt", kind: "main" })
  .box("warehouses", 11.2, 0, 3.8, 2.0, "warehouses\nBLR, BHI, GGN", { icon: "Warehouse", kind: "main" })
  .box("items", 5.6, 3.3, 4.3, 2.0, "order_items\nquantity > 0,\nprice **at the time of sale**", { icon: "ListBullets", kind: "main" })
  .box("products", 0, 3.3, 4.3, 2.0, "products\nsku (only once),\nprice today", { icon: "Tag", kind: "main" })
  .box("inventory", 11.2, 3.3, 3.8, 2.0, "inventory\non_hand, reserved\n**reserved <= on_hand**", { icon: "Package", kind: "main" })
  .arrow("orders>customers", "").arrow("orders>warehouses", "").arrow("items>orders", "").arrow("items>products", "").arrow("inventory>warehouses", "")
  .line([[13.1, 5.3], [13.1, 5.75], [2.15, 5.75], [2.15, 5.32]], { end: true });

sheets["locked-room"] = new Sheet(REF, "Three ways to the data in the locked room", "Only one of them gets a yes from the owner of the server")
  .box("net1", 0, 0.15, 3.8, 1.15, "You, on the internet", { icon: "Laptop", kind: "soft" }).box("db1", 11.2, 0.15, 3.8, 1.15, "Old database\nport 1433 open", { icon: "Database", kind: "dark" })
  .arrow("net1>db1", "a door for you is a door for everybody", { kind: "hot" })
  .box("net2", 0, 2.1, 3.8, 1.15, "You, with a VPN", { icon: "Laptop", kind: "soft" }).box("db2", 11.2, 2.1, 3.8, 1.15, "Old database", { icon: "Database", kind: "dark" })
  .arrow("net2>db2", "better, but you are now inside the whole network")
  .zone("Meridian's network, no way in", 7.0, 3.75, 8.0, 2.05, "dash")
  .box("cloud", 0, 4.3, 3.8, 1.15, "Cloud storage", { icon: "Cloud", kind: "soft" }).box("prog", 7.3, 4.3, 3.0, 1.15, "Small program\nreads views", { icon: "Gear", kind: "main" }).box("db3", 11.6, 4.3, 3.1, 1.15, "Old database", { icon: "Database", kind: "dark" })
  .arrow("prog>cloud", "goes out", { kind: "main" }).arrow("prog>db3", "", { kind: "main" })
  .icon("XCircle", 14.45, -0.22, 0.6, "D9570F").icon("CheckCircle", 14.4, 5.3, 0.62);

sheets["least-privilege"] = new Sheet(REF, "The smallest key that opens the doors you need", "The login may read five views and ask for one customer at a time, with a reason", 6.15)
  .box("svc", 0, 2.0, 3.5, 1.3, "Your program\nlogin `svc_ingest`", { icon: "Key", kind: "main" })
  .zone("Schema fde: the contract", 5.0, 0, 4.7, 5.7, "soft")
  .box("views", 5.35, 0.7, 4.0, 1.55, "5 views\norders, lines, products,\nstock, masked customers", { icon: "Eye", kind: "main" })
  .box("proc", 5.35, 2.75, 4.0, 1.0, "Procedure\none customer + reason", { icon: "IdentificationCard", kind: "hot" })
  .box("log", 5.35, 4.35, 4.0, 1.0, "Log\nwho, when, why", { icon: "Notebook", kind: "plain" })
  .zone("Schema dbo: the old tables", 11.0, 0, 4.0, 5.7, "dash")
  .box("t1", 11.3, 0.7, 3.4, 1.55, "Orders, lines,\nproducts, stock", { icon: "Table", kind: "dark" }).box("t2", 11.3, 2.75, 3.4, 1.0, "Customers", { icon: "Users", kind: "dark" })
  .arrow("svc>views.left", "read", { kind: "main" }).arrow("svc>proc.left", "ask", { kind: "main", leg: 1, t: 0.55 }).arrow("views>t1", "", { kind: "main" }).arrow("proc>t2", "", { kind: "main" }).arrow("proc>log", "first", { kind: "hot" })
  .line([[1.75, 3.3], [1.75, 5.95], [13, 5.95], [13, 5.72]], { kind: "hot", dash: true, end: true }).box("no", 0.15, 4.4, 3.2, 0.75, "Tables directly: denied", { kind: "bad", size: 21 });

sheets["dirty-orders"] = bars(REF, "238 of 12,000 old orders are broken", "Number of orders by kind of mistake, found with five short queries", { left: 6.2, rows: [["Total does not match the lines", 98, "hot"], ["Customer does not exist", 53], ["Quantity is zero or less", 31], ["Date that nobody can read", 29], ["Product does not exist", 27]] });

// ------------------------------------------------------------------ the cover: a locked room in a hill
const { G, O, INK, SL, W, G2, G3, G4, SUN, rect, circ, path, line, text, at, map, hill, person, rack, tree, lock, flag, cloud, scene } = s;
const signpost = (x, y) => rect(x - 8, y - 330, 16, 330, "8A6B4A", 4) + path(`M${x - 130} ${y - 320} h220 l34 32 l-34 32 h-220z`, G) + text(x - 22, y - 277, "DATA", 34, W) + path(`M${x + 130} ${y - 236} h-200 l-34 30 l34 30 h200z`, W, `stroke="#${G}" stroke-width="5"`) + text(x + 24, y - 194, "COFFEE", 30, G);
const scenes = {
  cover: scene(map({ seed: 6, ground: 690, floor: "F1F6F3" }), cloud(250, 170, 1), cloud(620, 110, 0.7), circ(1430, 130, 56, SUN),
    at(0, 0, `<g>${hill(11, 1130, 700, 9, 74, [G, "14694F", "1F7359", G2, "428C74"], "0B5D45", 0.86)}</g>`), rect(0, 690, 1600, 210, "F1F6F3"), path("M0 690 Q400 672 800 690 T1600 690 V720 H0Z", "DCE9E3"),
    flag(1165, 178, 120), rect(925, 380, 440, 322, "9AA8A2", 14), rect(947, 402, 396, 300, "20364C", 8), rack(970, 690, 108, 7), rack(1092, 690, 108, 7), rack(1214, 690, 108, 7),
    [0, 1, 2, 3, 4, 5, 6, 7].map((i) => rect(958 + i * 53, 402, 10, 300, "C5D0CB", 3)).join(""), rect(947, 520, 396, 14, "C5D0CB", 3), at(1146, 640, lock(0, 0, 1.15)),
    signpost(160, 760), tree(362, 730, 1.15), tree(446, 745, 0.8, "4B9A80"), tree(1510, 745, 1.3), tree(1440, 760, 0.85, "4B9A80"),
    person(620, 830, { s: 1.45, skin: 0, hair: "bun", shirt: O, pants: INK, bag: "B4541A", look: 1, left: [-64, -170], right: [66, -212], glasses: 1 }),
    at(712, 525, rect(-22, -52, 128, 92, W, 6, `stroke="#${G4}" stroke-width="4"`) + path("M-8 20 Q20 -34 48 0 T96 -28", "none", `stroke="#${G2}" stroke-width="5" fill="none"`) + circ(-6, 20, 6, O) + path("M84 -44 l16 16 M100 -44 l-16 16", "none", `stroke="#D9570F" stroke-width="6" stroke-linecap="round"`)),
    line([[690, 820], [800, 800], [900, 812], [1010, 770], [1120, 742]], O, 7, 'stroke-dasharray="2 20"')),
};
const deck = async (d, sheets) => {
  await d.cover("The FDE Launchpad", "The role, SQL and the old data in the locked room", "Welcome. Ask the group: who has ever built something that nobody used? Let two people tell their story. This module is about how that happens, and how you prevent it.");
  d.part("The role");
  await d.story("\"I cannot see my own orders\"", { who: "Priya Raman", role: "VP Operations, Meridian Retail", icon: "UserCircle", quote: "I get an Excel sheet once a day, and by then it is old. Can you build us a screen?", facts: [["ChatCircleText", "She asks for a screen", "That is a solution, not a problem."], ["CurrencyInr", "420 orders were late in October", "300 rupees of voucher for each of them. One in ten customers never came back."], ["Question", "Your first question", "\"How do you find out today that an order is late?\""]] }, "Read the quote aloud. Let the group say what they would build. Then show the third fact: a good FDE does not begin with a screen but with a question about yesterday.");
  await d.diagram(sheets["fde-loop"], "Walk through the six steps. Stay longest at Records, because everybody forgets it: the next engineer must not start at zero, and the product team at home hears from customers only through you.", { title: "The loop of a Forward Deployed Engineer" });
  await d.table("One job between four others", [["", "Asks", "Is finished when", "Leaves behind"], ["Software engineer", "How do we build this well?", "the ticket is closed", "code"], ["Consultant", "What should they do?", "the report is delivered", "slides"], ["Sales engineer", "Can our product do that?", "the contract is signed", "a demo"], ["**FDE**", "**What is the real problem, and is it gone?**", "**the customer works differently**", "**working software and its papers**"]], "None of these jobs is better than the others. Ask: which column would your last job stand in? The FDE needs a little of all four.", { widths: [2.3, 4, 3.1, 2.73] });
  d.part("Discovery");
  await d.diagram(sheets["ask-behind-the-ask"], "Tell the story of the school. Stop after the first box and ask how long an app for parents would take. Then go down step by step. The point: every step back made the solution smaller.", { title: "The ask behind the ask" });
  await d.compare("Ask about yesterday, not about tomorrow", { icon: "ThumbsDown", head: "People say yes to be polite", items: ["\"Would a dashboard help you?\"", "\"Is the data good?\"", "\"Is this important?\"", "\"What do you want?\""] }, { icon: "ThumbsUp", head: "Nobody can be polite about facts", items: ["\"How did you find out about the last late order?\"", "\"Show me an order with a mistake.\"", "\"What did it cost you last month?\"", "\"What do you do first in the morning?\""] }, "Exercise in pairs, five minutes: one is a restaurant owner who wants an app. The other may ask only questions about the last week. Change roles.");
  await d.diagram(sheets["four-papers"], "One page each. The orange box is the reason: in week six somebody remembers a promise that you never made. Show the finished examples in the folder templates.", { title: "Four papers, one page each" });
  d.part("SQL");
  await d.diagram(sheets["query-order"], "Most errors of the first month come from here. Write WHERE COUNT(*) > 5 on the board and let the group explain with this picture why it fails.", { title: "The order in which a query works" });
  await d.diagram(sheets["joins"], "Ask first: what happens to Neha? JOIN drops rows in silence, that is why reports lose orders. The second half shows the best trick of the week: find what is missing.", { title: "JOIN and LEFT JOIN" });
  await d.diagram(sheets["fan-out"], "A true kind of mistake: in our data it makes 5.4 million rupees out of nothing. The habit against it is simple: count the rows before the join and after it.", { title: "The fan-out trap" });
  await d.code("The best product in each category", `
WITH ranked AS (
  SELECT category, name, unit_price_paise,
>>         ROW_NUMBER() OVER (PARTITION BY category
>>                            ORDER BY unit_price_paise DESC)
         AS place
  FROM products
)
SELECT category, name
FROM ranked
WHERE place = 1;`, [["Columns", "PARTITION BY", "Look only at rows of the same category."], ["SortDescending", "ORDER BY", "The most expensive one gets number 1."], ["Sparkle", "Same trick, old data", "Partition by customer, newest first: duplicates are gone."]], "GROUP BY would give the price but lose the name. Show it live: python sql-gym/gym.py sql with this query. Then ask how to get the last three orders of each customer.", { file: "sql-gym", result: "Electronics   Headphones Pro\nKitchen       Steel Bottle Plus\nToys          Puzzle Box Max" });
  d.part("The locked room");
  await d.chart(sheets["dirty-orders"], [["ChatCircleText", "\"The data is clean\"", "Harish said it, and he believes it."], ["ListChecks", "Count, ask, put aside", "Never repair in silence. A guessed date is worse than none."], ["Handshake", "Be kind", "\"I found 238 orders that I do not understand. Can you help me?\""]], "Two percent sounds like little. At 20,000 orders a day it would be 400 angry customers. Ask: who should decide which total is right, the header or the lines? Answer: Finance, not you.", { title: "238 of 12,000 old orders are broken" });
  await d.diagram(sheets["locked-room"], "Let the group argue for the first way: it is so much easier. Then turn the direction around. Everybody uses this at home: the phone gets messages, although nobody can call into the router.", { title: "Three ways to the data" });
  await d.diagram(sheets["least-privilege"], "Follow the arrows. Point at the word first: the log is written before the data comes out. If the log fails, no data. Then ask what a thief could do with this password.", { title: "The smallest key that opens the doors" });
  await d.numbers("Prove it: ten attacks on our own rules", [["4 of 4", "allowed things work", "orders, masked customers, one contact with a reason"], ["6 of 6", "attacks are blocked", "read the table, wipe the log, change an order"], ["1", "line in the audit log", "who, which customer, why"]], "A permission that you never tested is a hope. Show the output of apply_access.py. In lab 1.3 the learners add a wrong rule on purpose and watch the test fail.", { say: "Show this list to the owner. Ten lines say more than a promise." });
  await d.closing("What to remember", [["Question", "Walk back from the wish to the problem"], ["Files", "Four papers, one page each, numbers instead of rubber words"], ["Rows", "Count before and after every JOIN"], ["Archive", "Count broken data, ask, put it aside"], ["Key", "Inside goes out, nobody comes in, and the key is small"]], "Lab 1.1: your first day at Meridian", "Close with the plan for the week. Homework: play the FDE Lab once and bring the one sentence that describes Priya's problem.");
};
module.exports = { sheets, scenes, deck, book: { mark: "M01", title: "The FDE Launchpad", sub: "The role, SQL and the old data in the locked room" } };
