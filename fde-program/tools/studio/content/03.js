const { Sheet, talk } = require("../lib/sheet");
const { bars, groups } = require("../lib/chart");
const s = require("../lib/scene");
const REF = "M03|The platform backend";
const sheets = {};
sheets["architecture"] = new Sheet(REF, "One backend, four kinds of visitors", "Everything that changes data goes through the same rules", 5.7)
  .box("shop", 0, 0.2, 2.6, 0.9, "Shop app", { icon: "ShoppingCart", kind: "soft" })
  .box("ops", 0, 1.6, 2.6, 0.9, "Dashboard", { icon: "Monitor", kind: "soft" })
  .box("pay", 0, 3.0, 2.6, 0.9, "Payment\npartner", { icon: "CreditCard", kind: "soft" })
  .box("agent", 0, 4.4, 2.6, 0.9, "AI agent", { icon: "Robot", kind: "soft" })
  .zone("Backend (FastAPI)", 4.3, 0, 5.2, 5.6)
  .box("api", 4.7, 0.6, 4.4, 1, "Doors: /api and /api/ws\nlogin, rights, checks", { icon: "DoorOpen", kind: "main" })
  .box("rules", 4.7, 2.2, 4.4, 1, "Rules\norders, payments, stock", { icon: "Scales", kind: "main" })
  .box("relay", 4.7, 4.1, 4.4, 1, "Relay\nsends events from the outbox", { icon: "Broadcast", kind: "main" })
  .box("db", 11.2, 2.0, 3.6, 1.4, "PostgreSQL\norders, payments,\nstock, outbox", { icon: "Database", kind: "dark" })
  .box("queue", 11.2, 4.1, 3.6, 1, "Queue (SQS)\nstock worker", { icon: "Queue", kind: "hot" })
  .arrow("shop>api.left").arrow("ops>api.left").arrow("pay>api.left").arrow("agent>api.left")
  .arrow("api>rules").arrow("rules>db", "one\ntransaction").arrow("db.bottom>relay.top", "", { via: [[13, 3.75], [6.9, 3.75]] })
  .arrow("relay>queue");
sheets["states"] = new Sheet(REF, "The life of an order", "Only these moves are allowed. Everything else is refused with 409", 5)
  .box("placed", 0, 1.9, 2, 1, "placed", { icon: "ShoppingCart", kind: "main" })
  .box("paid", 2.6, 1.9, 2, 1, "paid", { icon: "CreditCard", kind: "main" })
  .box("picking", 5.2, 1.9, 2, 1, "picking", { icon: "HandGrabbing", kind: "main" })
  .box("packed", 7.8, 1.9, 2, 1, "packed", { icon: "Package", kind: "main" })
  .box("shipped", 10.4, 1.9, 2, 1, "shipped", { icon: "Truck", kind: "main" })
  .box("delivered", 13, 1.9, 2, 1, "delivered", { icon: "House", kind: "main" })
  .box("cancelled", 4.6, 4, 3.2, 0.95, "cancelled\nshelf free, money back", { icon: "XCircle", kind: "hot" })
  .box("returned", 12.2, 4, 2.8, 0.95, "returned", { icon: "ArrowUUpLeft", kind: "soft" })
  .arrow("placed>paid").arrow("paid>picking").arrow("picking>packed").arrow("packed>shipped").arrow("shipped>delivered")
  .arrow("placed.bottom>cancelled.left", "", { kind: "hot", via: [[1, 4.47]] }).arrow("paid.bottom>cancelled.top", "", { kind: "hot", via: [[3.6, 3.45], [6.2, 3.45]] })
  .arrow("picking.bottom>cancelled.top", "", { kind: "hot" }).arrow("packed.bottom>cancelled.right", "", { kind: "hot", via: [[8.8, 4.47]] })
  .arrow("delivered>returned")
  .arrow("placed.top>picking.top", "cash on delivery", { dash: true, via: [[1, 0.95], [6.2, 0.95]] })
  .text(8.2, 0.55, 6.8, "**paid** is set only by a signed message\nof the payment partner. By no person.", { size: 21 });
sheets["race"] = talk(new Sheet(REF, "Two customers, one pan", "Look first, then write: both look at the same moment"),
  [["anna", "Anna", "User"], ["db", "Stock: 1 pan", "Database", "dark"], ["ben", "Ben", "User"]],
  [["anna>db", "how many are left?"], ["ben>db", "how many are left?"], ["db->anna", "**1**"], ["db->ben", "**1**", "hot"], ["anna>db", "write: 0 left"], ["ben>db", "write: 0 left", "hot"], ["=anna,ben", "One pan, two buyers", "hot"]]);
sheets["idempotency"] = talk(new Sheet(REF, "Pressing \"Buy\" twice in a tunnel", "The second request finds the key of the first one and gets the same answer"),
  [["app", "Shop app", "DeviceMobile"], ["api", "Backend", "HardDrives"], ["db", "Database", "Database", "dark"]],
  [["app>api", "POST /api/orders   **key 7f3a**"], ["api>db", "save order **and** key in one transaction"], ["api->app", "answer gets lost in the tunnel", "hot"],
   ["app>api", "the same request again   **key 7f3a**"], ["api>db", "I know this key: order 106001"], ["api->app", "201, order 106001 (the same answer)"]]);
sheets["webhook"] = new Sheet(REF, "A signature that only two can make", "Partner and platform know the same secret. It never travels", 4.9)
  .zone("Payment partner", 0, 0.2, 4.4, 4.5)
  .box("msg", 0.4, 0.9, 3.6, 1.1, "Message\n\"paid 1,821.98\"", { icon: "Envelope", kind: "soft" })
  .box("mix1", 0.4, 3.0, 3.6, 1.2, "HMAC\nmessage + time\n+ secret", { icon: "Key", kind: "main" })
  .zone("Meridian", 9.0, 0.2, 6, 4.5)
  .box("mix2", 9.4, 0.9, 5.2, 1.1, "Calculate it again\nsame bytes, same secret", { icon: "Key", kind: "main" })
  .box("same", 9.4, 3.0, 2.5, 1.2, "Equal\nand fresh:\npaid", { icon: "CheckCircle", kind: "dark" })
  .box("no", 12.1, 3.0, 2.5, 1.2, "Not equal\nor old:\n400", { icon: "Prohibit", kind: "hot" })
  .arrow("msg>mix1").arrow("mix1>mix2.left", "message, time\nand signature", { via: [[6.7, 3.6], [6.7, 1.45]], leg: 1 })
  .arrow("mix2>same.top").arrow("mix2>no.top", "", { kind: "hot" });
sheets["outbox"] = new Sheet(REF, "Write first, send later", "The event lies in our own database until somebody has it", 4.7)
  .box("order", 0, 0.8, 2.8, 1.1, "Place order", { icon: "ShoppingCart", kind: "main" })
  .zone("One transaction", 4.4, 0.1, 4.0, 4.4, "mint")
  .box("orders", 4.8, 0.8, 3.2, 1.1, "Table orders\n106231", { icon: "Table", kind: "dark" })
  .box("events", 4.8, 2.8, 3.2, 1.2, "Table events\norder.placed\nnot sent yet", { icon: "Tray", kind: "dark" })
  .box("relay", 9.6, 2.9, 2.2, 1, "Relay", { icon: "Broadcast", kind: "main" })
  .box("screens", 13, 1.2, 2, 1.1, "Screens", { icon: "Monitor", kind: "soft" })
  .box("queue", 13, 3.3, 2, 1.1, "Queue", { icon: "Queue", kind: "hot" })
  .arrow("order>orders").arrow("order.bottom>events.left", "", { via: [[1.4, 3.4]] }).arrow("events>relay").arrow("relay>screens").arrow("relay>queue")
  .text(9.4, 0.3, 5.6, "Crash after sending? Then it is sent\nagain. **Twice, but never lost.**", { size: 21 });
sheets["queue"] = new Sheet(REF, "A queue and a drawer for difficult letters", "Delete a message only after its work is saved", 5)
  .box("api", 0, 0.7, 3, 1.1, "API and relay", { icon: "HardDrives", kind: "main" })
  .box("q", 5.2, 0.7, 4, 1.1, "Queue (SQS)", { icon: "Queue", kind: "dark" })
  .box("w", 11.6, 0.7, 3.4, 1.1, "Worker", { icon: "Gear", kind: "main" })
  .box("dlq", 5.2, 3.4, 4, 1.2, "Dead-letter queue\nfailed five times", { icon: "Skull", kind: "hot" })
  .box("bell", 11.6, 3.4, 3.4, 1.2, "Alarm\na person reads it", { icon: "Bell", kind: "soft" })
  .arrow("api>q", "events").arrow("q>w", "1 take").arrow("w.bottom>q.bottom", "2 save the work, 3 delete", { via: [[13.3, 2.6], [7.2, 2.6]], leg: 1, dash: true })
  .arrow("q.bottom>dlq.top", "", { kind: "hot", from: 0.2, to: 0.2 }).arrow("dlq>bell", "", { kind: "hot" });
sheets["live"] = talk(new Sheet(REF, "Say where you stopped reading", "A laptop slept for thirty minutes and misses nothing"),
  [["b", "Dashboard", "Monitor"], ["s", "Backend", "HardDrives"]],
  [["b>s", "first message: my token, **after 235**"], ["s->b", "ready"], ["s>b", "236, 237, 238 … everything you missed", "hot"], ["s>b", "239, live"], ["=b,s", "More than 500 missing? \"Load the page fresh\"", "soft"]]);
sheets["oversell"] = bars(REF, "Sixty customers want twenty-five pans", "Orders that were accepted, 60 requests at the same moment, on PostgreSQL", { unit: "orders", left: 4, rows: [["Look, then write", 60, "hot"], ["UPDATE … WHERE", 25]] });
sheets["slowest"] = groups(REF, "The average hides the angry customers", "Time to place an order, 20 clients at once", { unit: "ms", left: 2.8, names: ["SQLite", "PostgreSQL"], rows: [["Median", [101, 240]], ["Slowest 1%", [2884, 361]]] });

const { G, O, INK, SL, MI, W, G2, G3, G4, SUN, BOX, BOX2, GREY, rect, circ, path, line, text, at, map, person, rack, parcel, truck, tree, cloud, scene, screen } = s;
const scenes = {
  cover: scene(map({ seed: 33, ground: 690, floor: "E9F2EE" }), rect(120, 110, 1360, 580, "DCEAE4", 18),
    rect(170, 160, 330, 210, W, 12), screen(180, 170, 310, 190, "chart"), rect(1100, 160, 330, 210, W, 12), screen(1110, 170, 310, 190, "list"),
    circ(800, 262, 96, INK), circ(800, 262, 82, W), line([[800, 262], [800, 204]], INK, 10, 'stroke-linecap="round"'), line([[800, 262], [842, 284]], O, 10, 'stroke-linecap="round"'),
    rack(560, 690, 120, 7), rack(690, 690, 120, 7), rack(960, 690, 120, 7),
    person(330, 760, { s: 1.35, skin: 3, hair: "bun", shirt: G, pants: INK, left: [-60, -140], right: [96, -190], headset: 1 }),
    rect(360, 610, 300, 150, G2, 12), rect(345, 590, 330, 30, G, 8), text(510, 700, "ORDERS", 40, W),
    rect(900, 610, 300, 150, O, 12), rect(885, 590, 330, 30, "D9570F", 8), text(1050, 700, "PAYMENTS", 36, INK),
    person(1290, 760, { s: 1.35, skin: 1, hair: "short", shirt: W, vest: O, pants: "20364C", look: -1, left: [-104, -180], right: [66, -130], helmet: SUN }),
    parcel(415, 590, 70, 58, BOX), parcel(540, 590, 84, 70, BOX2), circ(985, 566, 24, SUN), circ(1030, 566, 24, SUN), circ(1008, 530, 24, SUN),
    line([[675, 640], [900, 640]], INK, 10), circ(787, 640, 20, O), tree(70, 780, 0.9), tree(1540, 790, 1)),
};

const deck = async (d, sheets) => {
  await d.cover("The Platform Backend", "Orders, payments and live updates that stay right under pressure", "Welcome. Ask who has ever paid twice in an online shop. There is nearly always somebody.");
  d.part("The problem");
  await d.story("A customer pays twice", { who: "Sofia Khan", role: "Customer Support Lead, Meridian Retail", icon: "Headset", quote: "Every Monday I give money back to people who paid twice. They swear that they pressed only once.", facts: [["Train", "The tunnel", "The order was saved, only the answer was lost."], ["Package", "25 pans, 60 buyers", "At the Diwali sale everybody pressed at once."], ["ArrowClockwise", "F5 all day", "Arjun wants a screen that shows what happens."]] }, "Three complaints, three technical problems: idempotency, race conditions, live updates.");
  await d.diagram(sheets["architecture"], "Walk from the left to the right. Stress that the AI agent of Module 6 uses the same doors.");
  await d.table("Say no clearly", [["Answer", "Means", "Whose turn is it?"], ["401", "I do not know you", "Log in"], ["403", "You may not do that", "Ask somebody else"], ["409", "Not possible in the present state", "Reload and decide again"], ["422", "I do not understand you", "The programmer of the caller"], ["503", "Not now", "Wait and try again"], ["500", "A bug", "We"]], "Ask the group: the order is already shipped, somebody wants to cancel it. Which number? 409.", { widths: [1.2, 3, 3] });
  d.part("Right under pressure");
  await d.diagram(sheets["states"], "Only the right moves are written down. Everything else is forbidden by itself.");
  await d.diagram(sheets["race"], "Let two people play Anna and Ben with a sheet of paper as the database.");
  await d.code("Ask and write in one breath", `
changed = session.execute(
    update(Stock)
    .where(Stock.sku == sku,
>>           Stock.on_hand - Stock.reserved >= wanted)
    .values(reserved=Stock.reserved + wanted))
if changed.rowcount == 0:
    missing.append(sku)      # sold out`, [["Lock", "Condition inside", "The database checks it again for each customer."], ["SortAscending", "Always sorted", "Two baskets never wait for each other in a circle."]], "The whole trick is the WHERE clause.", { file: "app/services/stock.py", result: "{201: 25, 'out_of_stock': 35}\nPASS  never sold more than we had" });
  await d.chart(sheets["oversell"], [["Warning", "35 too many", "And the shop still believed that 21 pans are left."], ["Laptop", "Green on the laptop", "SQLite lets only one writer in. It hides this mistake."]], "Real measurement. The wrong version passed the same test with SQLite. Test with the database of production.", { title: "Sixty customers want 25 pans" });
  await d.diagram(sheets["idempotency"], "The key belongs to the wish, not to the message. It is made once, before the first try.");
  await d.cards("Three problems, three tools", [["Key", "Idempotency key", "The **same** person sends the same wish twice."], ["GitDiff", "Version", "**Different** people decide on an old picture."], ["Lock", "UPDATE … WHERE", "Many people want the **last** item."]], "A favourite interview question. Do not mix them up.");
  d.part("Money and messages");
  await d.diagram(sheets["webhook"], "Use the exact bytes, compare in constant time, look at the clock.");
  await d.diagram(sheets["outbox"], "Save and tell are two steps with a gap. The outbox closes the gap.");
  await d.diagram(sheets["queue"], "Delete after the work. Poison gets its own drawer and an alarm.");
  await d.diagram(sheets["live"], "Three traps: slow clients, sleeping laptops, tokens in addresses.");
  d.part("Safe and visible");
  await d.compare("Two ways to guard a door", { icon: "XCircle", head: "Only polite", items: ["The button is hidden", "`md5` for passwords", "\"Unknown username\"", "Count wrong tries **after** the check"] }, { icon: "CheckCircle", head: "Protected", items: ["The server checks every request", "scrypt: slow on purpose, with salt", "\"Wrong username or password\"", "Count first: 7 of 100 guesses get through"] }, "100 guesses at the same moment: 7 were checked, 93 got 429.");
  await d.chart(sheets["slowest"], [["Clock", "1 of 100 waits", "2.9 seconds, although the median is 101 ms."], ["Users", "200 a day", "With 20,000 orders, one percent is many people."]], "Look at p99. SQLite has the better median and the much worse slowest percent, because writers queue.", { title: "The average hides angry customers" });
  await d.closing("What to remember", [["Handshake", "The client says what it wants, the server decides what is true"], ["Database", "Commit first, answer second"], ["Lock", "Ask and write in one statement"], ["Key", "One key per wish makes a second try harmless"], ["Tray", "Save the event with the change, send it later"], ["ChartLine", "Look at p99, not at the average"]], "Lab 3.2: build the race yourself, and see your laptop hide it", "Close with the project: five hundred coupons, and Grace asks how you know that it was not 501.");
};
module.exports = { sheets, scenes, deck, book: { mark: "M03", title: "The Platform Backend", sub: "Orders, payments and live updates that stay right under pressure" } };
