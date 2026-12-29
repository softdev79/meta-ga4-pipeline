const { Sheet, talk } = require("../lib/sheet");
const { bars, groups, lines } = require("../lib/chart");
const s = require("../lib/scene");
const REF = "M04|The ops dashboard";
const sheets = {};
const { G, O, INK, SL, MI, W, G2, G3, G4, SUN, BOX, BOX2, GREY, rect, circ, path, line, text, at, map, person, rack, parcel, truck, tree, cloud, scene, screen } = s;

sheets["parts"] = new Sheet(REF, "The program runs in Arjun's browser", "The server gives a few files once. After that the page talks to the API by itself", 5.6)
  .zone("In the browser", 4.2, 0, 6.1, 5.5)
  .box("arjun", 0, 2.1, 2.8, 1.1, "Arjun\nclicks and reads", { icon: "User", kind: "soft" })
  .box("pages", 4.6, 0.7, 5.3, 1.1, "Pages\nOverview, Orders, Stock", { icon: "Layout", kind: "main" })
  .box("copy", 4.6, 2.3, 5.3, 1.1, "Copies of the data\nTanStack Query", { icon: "Copy", kind: "main" })
  .box("api", 4.6, 3.9, 2.5, 1.1, "api.ts\nasks", { icon: "ChatText", kind: "plain" })
  .box("live", 7.4, 3.9, 2.5, 1.1, "live.ts\nlistens", { icon: "Broadcast", kind: "plain" })
  .box("back", 12, 2.9, 3, 1.4, "Backend\nModule 3", { icon: "HardDrives", kind: "dark" })
  .box("files", 12, 0.7, 3, 1.1, "Three files\nS3 or Vite", { icon: "Files", kind: "soft" })
  .arrow("arjun>pages.left").arrow("copy>pages").arrow("api.top>copy.bottom", "", { to: 0.236 }).arrow("live.top>copy.bottom", "", { to: 0.764 })
  .arrow("files>pages", "once", { dash: true })
  .arrow("back.left>live.right", "events", { kind: "hot", via: [[11, 3.6], [11, 4.45]] })
  .arrow("api.bottom>back.bottom", "questions", { via: [[5.85, 5.3], [13.5, 5.3]] });

sheets["components"] = new Sheet(REF, "A page made of small functions", "Data goes in at the top, the page comes out", 5.4)
  .box("app", 5.9, 0, 3.2, 0.9, "App", { icon: "Browser", kind: "dark" })
  .box("orders", 5.9, 1.6, 3.2, 0.9, "Orders", { icon: "ListChecks", kind: "main" })
  .box("over", 1.2, 1.6, 3.2, 0.9, "Overview", { icon: "ChartBar", kind: "main" })
  .box("stock", 10.6, 1.6, 3.2, 0.9, "Stock", { icon: "Package", kind: "main" })
  .box("tile", 0, 3.4, 2.6, 1, "Tile\nused 5 times", { icon: "SquaresFour", kind: "soft" })
  .box("filters", 3.4, 3.4, 2.6, 1, "Filters", { icon: "Funnel", kind: "soft" })
  .box("pill", 6.2, 3.4, 2.6, 1, "StatusPill\nused 26 times", { icon: "Tag", kind: "hot" })
  .box("drawer", 9.0, 3.4, 2.6, 1, "OrderDrawer", { icon: "Sidebar", kind: "soft" })
  .box("err", 12.4, 3.4, 2.6, 1, "ErrorNote\non every page", { icon: "Warning", kind: "soft" })
  .arrow("app>orders").arrow("app.bottom>over.top", "", { via: [[7.5, 1.25], [2.8, 1.25]] }).arrow("app.bottom>stock.top", "", { via: [[7.5, 1.25], [12.2, 1.25]] })
  .arrow("over.bottom>tile.top", "", { via: [[2.8, 2.95], [1.3, 2.95]] })
  .arrow("orders.bottom>filters.top", "", { via: [[7.5, 2.95], [4.7, 2.95]] }).arrow("orders>pill").arrow("orders.bottom>drawer.top", "", { via: [[7.5, 2.95], [10.3, 2.95]] })
  .arrow("stock.bottom>err.top", "", { via: [[12.2, 2.95], [13.7, 2.95]] });

sheets["live-update"] = new Sheet(REF, "Small change now, full truth soon", "Many events, but at most one refresh per second", 5.2)
  .box("event", 0, 1.9, 3.2, 1.2, "Event 413\norder 106010: picking", { icon: "Lightning", kind: "hot" })
  .box("word", 5, 0.4, 4, 1.2, "At once\nchange one word", { icon: "PencilSimple", kind: "main" })
  .box("clock", 5, 3.3, 4, 1.2, "Is the clock running?\nIf not: start it, 1 second", { icon: "Timer", kind: "main" })
  .box("screen", 11.6, 0.4, 3.4, 1.2, "Row on the screen", { icon: "Monitor", kind: "soft" })
  .box("ask", 11.6, 3.3, 3.4, 1.2, "Ask the backend\nlists and numbers", { icon: "HardDrives", kind: "dark" })
  .arrow("event.right>word.left").arrow("event.right>clock.left").arrow("word>screen", "0 ms").arrow("clock>ask", "after 1 s")
  .arrow("ask>screen", "the truth", { kind: "hot" });

sheets["conflict"] = talk(new Sheet(REF, "Two people, one button", "The version tells the server which picture somebody has seen"),
  [["arjun", "Arjun", "User"], ["api", "Backend", "HardDrives", "dark"], ["sofia", "Sofia", "User"]],
  [["api->arjun", "order 106008, paid, **version 2**"], ["api->sofia", "order 106008, paid, **version 2**"], ["sofia>api", "cancel, I saw **version 2**"], ["api->sofia", "done, now version 3"],
   ["arjun>api", "start picking, I saw **version 2**", "hot"], ["api->arjun", "409, order_changed", "hot"], ["arjun>api", "then show me the order again"], ["=arjun,api", "cancelled, version 3, no button"]]);

sheets["cloudfront"] = new Sheet(REF, "One address for page and API", "For the browser there is only one website", 5.2)
  .box("user", 0, 1.8, 2.7, 1.2, "Arjun\nin Bhiwandi", { icon: "DeviceMobile", kind: "soft" })
  .zone("AWS", 4.6, 0, 10.4, 5)
  .box("cdn", 5.0, 1.8, 3.2, 1.2, "CloudFront\nnear Arjun", { icon: "GlobeHemisphereEast", kind: "main" })
  .box("s3", 11.3, 0.7, 3.4, 1.2, "S3, private\nthree files", { icon: "Files", kind: "dark" })
  .box("ec2", 11.3, 3.2, 3.4, 1.2, "Server of Module 3\nport 8000", { icon: "HardDrives", kind: "dark" })
  .arrow("user>cdn", "HTTPS").arrow("cdn.right>s3.left", "everything else", { via: [[8.8, 2.4], [8.8, 1.3]] }).arrow("cdn.right>ec2.left", "/api/*", { kind: "hot", via: [[8.8, 2.4], [8.8, 3.8]] })
  .text(5.0, 3.35, 3.6, "Bucket and server let in\n**only** CloudFront.", { size: 21 });

sheets["fingerprint"] = new Sheet(REF, "First the new files, then the pointer", "A new content gets a new name, so old files are never wrong", 4.6)
  .box("i1", 0, 0.4, 3.6, 1.1, "index.html\nask every time", { icon: "FileHtml", kind: "main" })
  .box("a1", 5.2, 0.4, 4.4, 1.1, "index-Cvz-lcmx.js\nkeep for one year", { icon: "FileJs", kind: "soft" })
  .box("i2", 0, 3.0, 3.6, 1.1, "index.html\nnew content", { icon: "FileHtml", kind: "main" })
  .box("a2", 5.2, 3.0, 4.4, 1.1, "index-Dt4GwW0n.js\na new name", { icon: "FileJs", kind: "hot" })
  .arrow("i1>a1").arrow("i2>a2").arrow("i1>i2", "your change", { dash: true })
  .num(1, 10.6, 3.25).text(11.2, 3.0, 3.8, "upload the new file", { size: 22 }).num(2, 10.6, 3.95).text(11.2, 3.7, 3.8, "then index.html", { size: 22 })
  .text(10.3, 0.55, 4.6, "stays for people who\nstill have the old page open", { size: 21, color: "5B6B7A" });

const pane = (x, y, w, h) => rect(x, y, w, h, "D5E8E0", 6);
const scenes = {
  cover: scene(map({ seed: 47, ground: 640, floor: "E3EDE8" }), cloud(260, 170, 1), cloud(1290, 130, 1.2),
    rect(90, 470, 420, 190, GREY, 6), rect(90, 440, 420, 44, G2, 6), text(300, 474, "BHIWANDI", 26, W), rect(130, 540, 90, 120, INK, 4), rect(250, 540, 90, 120, INK, 4), rect(370, 540, 90, 120, INK, 4),
    rect(1130, 470, 400, 190, GREY, 6), rect(1130, 440, 400, 44, G2, 6), text(1330, 474, "BENGALURU", 26, W), rect(1170, 540, 90, 120, INK, 4), rect(1285, 540, 90, 120, INK, 4), rect(1400, 540, 90, 120, INK, 4),
    path("M700 820 L735 380 L905 380 L940 820 Z", G), path("M745 820 L765 380 L795 380 L785 820 Z", G2), rect(785, 700, 80, 120, INK, 6),
    path("M520 120 L1120 120 L1040 430 L600 430 Z", "C5DED4"), 
    screen(715, 190, 210, 130, "chart"),
    person(645, 600, { s: 1.2, skin: 2, hair: "short", shirt: W, pants: INK, headset: 1, left: [-40, -100], right: [78, -200], bust: 1 }),
    person(995, 600, { s: 1.2, skin: 1, hair: "long", shirt: O, pants: INK, headset: 1, look: -1, left: [-78, -190], right: [40, -100], bust: 1 }),
    rect(570, 425, 500, 36, INK, 8), rect(500, 90, 640, 40, INK, 10), rect(810, 40, 14, 60, INK), circ(817, 36, 16, O), path("M850 18 Q880 36 850 56", "none").replace("/>", ` stroke="${O}" stroke-width="8"/>`),
    path("M784 18 Q754 36 784 56", "none").replace("/>", ` stroke="${O}" stroke-width="8"/>`),
    truck(210, 830, 0.85, O, "MERIDIAN"), truck(1130, 840, 0.85, G, "MERIDIAN"), tree(60, 760, 0.9), tree(1555, 770, 0.9)),
};

const deck = async (d, sheets) => {
  await d.cover("The Ops Dashboard", "A live screen that people trust", "Welcome. Ask everybody to name one program at work that they hate, and why.");
  d.part("For people");
  await d.story("Four calls before nine", { who: "Arjun Mehta", role: "Warehouse Ops Manager, Meridian Retail", icon: "User", quote: "I press F5 all morning, and then I still have to call three warehouses.", facts: [["Clock", "07:58", "He looks for the oldest orders first, every day."], ["Phone", "4 calls", "“How many do you have in packing?”"], ["Copy", "By hand", "He copies order numbers from window to window."]] }, "All this came from one hour of silent watching, not from a requirement paper.");
  await d.photo("Five seconds", "screen-overview.jpg", [["Warning", "Two boxes shout", "Everything else is quiet."], ["CursorClick", "Every number is a door", "A click leads to the orders behind it."], ["WifiHigh", "“Live”", "The most honest word on the page."]], "Show it for five seconds, then hide it. What do they remember?");
  await d.cards("Four states, not one", [["Table", "Data", "The day when all is well."], ["Hourglass", "Loading", "Grey bars in the shape of the table. Nothing jumps."], ["Tray", "Nothing there", "Say so. A white page looks broken."], ["Plugs", "Error", "What happened, and what can the person do?"]], "Beginners build only the first one.", { columns: 4 });
  d.part("How it is built");
  await d.diagram(sheets["parts"], "The code runs on Arjun's computer. So no secrets and no rules that must hold.");
  await d.code("Mistakes before the start", `
export type Status = "placed" | "paid" | "picking" | ...

export interface OrderSummary {
  id: number;
  status: Status;
>>  total_paise: number;     // renamed by the backend team
}`, [["Lightning", "Three places", "Found in half a second, nothing was started."], ["Handshake", "A contract", "types.ts here, schemas.py there."]], "Rename the field live and run the checker.", { file: "src/types.ts", result: "Orders.tsx(78,55): error TS2551: Property 'total_paise'\ndoes not exist on type 'OrderSummary'." });
  await d.diagram(sheets["components"], "One function, one job. If you cannot say in one sentence what it shows, cut it.");
  await d.steps("Where does this value live?", [["Calculator", "Calculate it", "Number of late orders"], ["HardDrives", "Server", "Orders: you hold a copy"], ["LinkSimple", "Address", "Filters, open order"], ["PencilSimple", "State", "Text not finished yet"]], "The best state is no state.", { sub: "Ask in this order. Most values never reach the end" });
  d.part("Live");
  await d.diagram(sheets["live-update"], "The event says that something changed. The server says what is true.");
  await d.diagram(sheets["conflict"], "409 alone helps nobody. Show the new facts and only the buttons that are possible now.");
  await d.compare("When the line breaks", { icon: "XCircle", head: "The page lies", items: ["Old numbers, no word about it", "“Error: Failed to fetch”", "All screens come back at once", "Load everything again"] }, { icon: "CheckCircle", head: "The page is honest", items: ["“Reconnecting” at the top", "What happened, what we do", "1, 2, 4 … 30 seconds, with dice", "“After 412, please”"] }, "Stop the backend in front of the class.");
  d.part("For everybody, everywhere");
  await d.photo("Imran cannot tell red from green", "screen-colourblind.jpg", [["Eye", "1 man in 12", "Our green is brown for him."], ["TextT", "The word stays", "Colour only helps to find it."], ["Keyboard", "No mouse", "Tab, Enter and Escape are enough."]], "Chrome can show this: Rendering, Emulate vision deficiencies.");
  await d.cards("Three kinds of tests", [["Function", "Small parts", "Does the pause grow, and does it stop at 30 seconds?"], ["CursorClick", "Like a person", "Find the button “Start picking” and press it. 16 tests in 2 seconds."], ["Browser", "Real browser", "One way through everything. It found what the others missed."]], "The white page: 16 green tests, broken in the new Chrome.", { hot: 2 });
  await d.diagram(sheets["fingerprint"], "The same thought as in Module 2: data first, manifest last.");
  await d.diagram(sheets["cloudfront"], "One address, so there is no CORS. Two closed doors behind it.");
  await d.closing("What to remember", [["Eye", "Watch the person at work before you draw"], ["Copy", "The screen shows a copy, so tell its age"], ["Lightning", "One word now, the full truth once per second"], ["Users", "Somebody else was faster? Show the new facts"], ["TextT", "Never colour alone"], ["Files", "New files first, index.html last"]], "Lab 4.1: start it, and add a box of your own", "Homework: the five-second test with somebody from the family.");
};

module.exports = { sheets, scenes, deck, book: { mark: "M04", title: "The Ops Dashboard", sub: "A live screen that people trust, built with React and TypeScript" } };
