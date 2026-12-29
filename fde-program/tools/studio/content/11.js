// Module 11: pictures, slides and handbook. See ../README.md for the language used here.
const { Sheet, talk } = require("../lib/sheet"); const { bars, groups, lines } = require("../lib/chart"); const s = require("../lib/scene");
const REF = "M11|AWS and Terraform"; const sheets = {};
const { G, O, INK, SL, MI, W, G2, G3, G4, SUN, BOX, GREY, rect, circ, path, line, text, map, person, cloud } = s;

sheets["loop"] = new Sheet(REF, "A plan you can read", "Nothing happens before you have read it and said yes", 5)
  .box("w", 0.3, 1.2, 3.2, 1.6, "Write\nwhat should exist", { icon: "NotePencil", kind: "plain" })
  .box("p", 4.6, 1.2, 3.2, 1.6, "terraform plan\nwhat would change?", { icon: "MagnifyingGlass", kind: "hot" })
  .box("a", 8.9, 1.2, 3.2, 1.6, "terraform apply\nafter your “yes”", { icon: "CheckCircle", kind: "main" })
  .box("c", 12.9, 1.2, 1.9, 1.6, "AWS", { icon: "Cloud", kind: "dark" })
  .arrow("w>p", "").arrow("p>a", "").arrow("a>c", "").arrow("p.bottom>w.bottom", "not what I wanted", { via: [[6.2, 3.9], [1.9, 3.9]], dash: true });
sheets["state"] = new Sheet(REF, "Three things that are compared", "A plan looks at all three. Without the notebook, everything is built a second time", 5.6)
  .box("f", 0.4, 0.8, 4.2, 1.6, "Your files\nwhat should be there", { icon: "FileCode", kind: "main" })
  .box("s", 5.4, 0.8, 4.2, 1.6, "The state\nwhat I built last time", { icon: "Notebook", kind: "hot" })
  .box("r", 10.4, 0.8, 4.2, 1.6, "AWS\nwhat is really there", { icon: "Cloud", kind: "dark" })
  .box("p", 5.4, 3.7, 4.2, 1.3, "The plan", { icon: "ListChecks", kind: "soft" })
  .arrow("f.bottom>p.left", "").arrow("s.bottom>p.top", "").arrow("r.bottom>p.right", "")
  .text(0.4, 5.1, 4.8, "The state: in a bucket, with a lock", { size: 18, color: SL }).text(10.4, 5.1, 4.4, "Different by hand? That is drift", { size: 18, color: SL });
sheets["network"] = new Sheet(REF, "Our piece of land", "Two zones, four streets, and one front entrance", 6.2)
  .box("c", 0.2, 1.1, 2.4, 1.2, "CloudFront", { icon: "GlobeHemisphereEast", kind: "hot" })
  .zone("VPC 10.70.0.0/16", 3.4, 0.1, 11.4, 6.0, "soft")
  .zone("Zone a", 3.8, 0.6, 5.2, 5.3, "dash").zone("Zone b", 9.3, 0.6, 5.2, 5.3, "dash")
  .zone("public 10.70.1.0/24", 4.1, 1.05, 4.6, 1.75, "mint").zone("public 10.70.2.0/24", 9.6, 1.05, 4.6, 1.75, "mint")
  .zone("private 10.70.11.0/24", 4.1, 3.35, 4.6, 2.3, "white").zone("private 10.70.12.0/24", 9.6, 3.35, 4.6, 2.3, "white")
  .box("s", 4.9, 1.5, 3.0, 1.05, "Server", { icon: "HardDrives", kind: "main" })
  .box("d", 4.9, 4.1, 3.0, 1.2, "Database\nand the cache", { icon: "Database", kind: "dark" })
  .box("e", 10.4, 4.1, 3.0, 1.2, "second copy\nif you pay for it", { icon: "Copy", kind: "ghost" })
  .text(9.9, 1.75, 4.1, "free for the second server", { size: 18, color: SL })
  .text(0.2, 3.7, 2.9, "Private means: the street has no sign to the internet", { size: 18, color: SL })
  .arrow("c.right>s.left", "", { kind: "hot", via: [[3.75, 1.7], [3.75, 2.02]] }).arrow("s.bottom>d.top", "").arrow("d--e", "", { dash: true });
sheets["throwaway"] = new Sheet(REF, "What is where", "Then the server is nothing that anybody must be afraid of", 5.6)
  .box("s", 5.4, 1.7, 4.2, 1.9, "The server\nmay burn at any time", { icon: "HardDrives", kind: "ghost", size: 26 })
  .box("d", 0.3, 0.4, 3.9, 1.4, "Data\nin RDS", { icon: "Database", kind: "dark" }).box("p", 0.3, 3.5, 3.9, 1.4, "Programs\nimages with a number", { icon: "Package", kind: "main" })
  .box("k", 10.8, 0.4, 3.9, 1.4, "Knowledge\nin Terraform", { icon: "FileCode", kind: "main" }).box("n", 10.8, 3.5, 3.9, 1.4, "“Which release ran?”\nin Parameter Store", { icon: "Note", kind: "hot" })
  .arrow("s.left>d.right", "").arrow("s.left>p.right", "").arrow("k.left>s.right", "").arrow("n.left>s.right", "");
sheets["edge"] = new Sheet(REF, "The way of a request", "The proof takes place close to Priya, and not in Virginia", 5.6)
  .box("p", 0.2, 1.5, 2.8, 1.5, "Priya\non the road", { icon: "DeviceMobile", kind: "plain" })
  .box("n", 0.2, 4.0, 2.8, 1.3, "DNS\nthe phone book", { icon: "AddressBook", kind: "soft" })
  .box("c", 6.4, 1.5, 3.4, 1.5, "CloudFront\na house near you", { icon: "GlobeHemisphereEast", kind: "hot" })
  .box("k", 6.4, 4.0, 3.4, 1.3, "/assets\nis kept", { icon: "Images", kind: "soft" })
  .box("s", 12.4, 1.5, 2.4, 1.5, "Server", { icon: "HardDrives", kind: "main" })
  .arrow("p.bottom>n.top", "").arrow("p>c", "encrypted", { kind: "main" }).arrow("c>s", "open!", { kind: "hot", dash: true }).arrow("c.bottom>k.top", "")
  .text(3.6, 0.7, 4.8, "certificate, renews itself", { size: 18, color: SL }).text(10.4, 3.4, 4.4, "/api: never kept. The gap to the server is on the list for Module 13", { size: 18, color: SL });
sheets["pipeline"] = new Sheet(REF, "From a commit to the server", "Without a key. AWS reads a signed letter and lends out rights for one hour", 6.2)
  .zone("GitHub", 0.2, 0.2, 9.3, 2.6, "mint").zone("AWS", 0.2, 3.3, 14.6, 2.8, "soft")
  .box("t", 0.5, 0.9, 2.6, 1.4, "Tests\nand the exam", { icon: "CheckCircle", kind: "main" }).box("y", 3.7, 0.9, 2.5, 1.4, "A person\nsays yes", { icon: "Hand", kind: "hot" }).box("r", 6.7, 0.9, 2.5, 1.4, "Robot\nbuilds", { icon: "Robot", kind: "main" })
  .box("i", 11.0, 0.9, 3.7, 1.4, "The letter\n“this repository, live”", { icon: "Envelope", kind: "plain" })
  .box("a", 11.0, 4.2, 3.7, 1.4, "Rights\nfor one hour", { icon: "Clock", kind: "hot" })
  .box("g", 6.4, 4.2, 3.2, 1.4, "Images,\nthen one file", { icon: "Package", kind: "main" }).box("s", 0.6, 4.2, 3.6, 1.4, "Server\nstarts one script", { icon: "HardDrives", kind: "dark" })
  .arrow("t>y", "").arrow("y>r", "").arrow("r>i", "").arrow("i.bottom>a.top", "").arrow("a>g", "").arrow("g>s", "“release 3fd25fb”", { size: 17 });
sheets["release"] = talk(new Sheet(REF, "A release that goes back by itself", "39 seconds in our test, 4,777 visits, 0 errors"), [["r", "release.sh", "Terminal"], ["s", "Server", "HardDrives"], ["n", "New copies", "Cube", "hot"], ["o", "Old copies", "Cube"], ["v", "Visitors", "Users"]],
  [["v>o", "all the time"], ["r>s", "bring out 4712"], ["s>n", "start"], ["n->s", "crash, not ready", "hot"], ["=s,n", "patience is over", "hot"], ["s>o", "apply 4711 again"], ["s->r", "4711 is running"]], { gap: 0.72, size: 17 });
sheets["cost"] = bars(REF, "Where the money goes", "A normal month: about 906 US dollars, that is 0.13 rupees per order", { unit: "USD", left: 5.2, rows: [["Database, two copies", 245, "hot"], ["Servers", 210], ["CloudFront", 114], ["Support plan", 75], ["Kubernetes control", 73], ["Ways out (NAT)", 68], ["Everything else", 121]] });
sheets["eks"] = new Sheet(REF, "k3s or EKS", "AWS takes the helmsman off your hands, not the ships", 5.8)
  .zone("k3s: one server, all in it", 0.3, 0.2, 5.6, 5.3, "mint").zone("EKS", 6.7, 0.2, 8.0, 5.3, "soft")
  .box("a", 0.7, 0.9, 4.8, 1.2, "Helmsman", { icon: "SteeringWheel", kind: "main" }).box("b", 0.7, 2.4, 4.8, 1.2, "Front door, disks, network", { icon: "Door", kind: "main" }).box("c", 0.7, 3.9, 4.8, 1.2, "Your containers", { icon: "Cube", kind: "plain" })
  .box("x", 7.1, 0.9, 7.2, 1.2, "Helmsman: AWS runs him in three zones\n73 USD per month, three upgrades per year", { icon: "SteeringWheel", kind: "hot" }).box("y", 7.1, 2.4, 7.2, 1.2, "Front door, disks, network rules\nyou add them, and switch them on", { icon: "Wrench", kind: "bad" }).box("z", 7.1, 3.9, 3.4, 1.2, "Server\nyour containers", { icon: "Cube", kind: "plain" }).box("q", 10.9, 3.9, 3.4, 1.2, "Server\nand more of them", { icon: "Cube", kind: "plain" });
sheets["architecture"] = new Sheet(REF, "What belongs to what", "live/main.tf on one page: nine modules, each with one job", 6.2)
  .box("w", 0.3, 0.3, 3.5, 1.3, "network\ntwo zones, four streets", { icon: "Network", kind: "soft" }).box("k", 0.3, 2.4, 3.5, 1.3, "secrets\nsix passwords", { icon: "Key", kind: "soft" }).box("r", 0.3, 4.5, 3.5, 1.3, "registry\nimages, releases", { icon: "Package", kind: "soft" })
  .box("d", 5.7, 0.3, 3.4, 1.3, "database", { icon: "Database", kind: "dark" }).box("c", 5.7, 2.4, 3.4, 1.3, "cache\noptional", { icon: "Lightning", kind: "ghost" }).box("s", 5.7, 4.5, 3.4, 1.3, "server", { icon: "HardDrives", kind: "main" })
  .box("p", 11.2, 0.3, 3.5, 1.3, "watch\nalarms, budget", { icon: "Bell", kind: "soft" }).box("e", 11.2, 2.4, 3.5, 1.3, "edge\nthe address", { icon: "GlobeHemisphereEast", kind: "hot" }).box("g", 11.2, 4.5, 3.5, 1.3, "pipeline\nthe robot", { icon: "Robot", kind: "soft" })
  .arrow("w>d", "").arrow("k.right>d.left", "").arrow("r>s", "").arrow("s.top>c.bottom", "").arrow("s.right>e.left", "", { from: 0.25, via: [[10.1, 4.82], [10.1, 3.05]] }).arrow("e.top>p.bottom", "").arrow("d>p", "").arrow("g>s", "");

// a building in the clouds: on the left still a drawing, on the right already real
const win = (x, y, c, o = "") => rect(x, y, 46, 58, c, 4) + (o ? line([[x, y], [x + 46, y], [x + 46, y + 58], [x, y + 58], [x, y]], o, 3) : "");
const rows = [250, 340, 430, 520]; const BP = "2F6F9F";
const scenes = { cover: s.scene(map({ seed: 11, ground: 900, floor: "E3F1EB" }),
  cloud(230, 150, 1.0), cloud(1400, 130, 0.9), cloud(1290, 350, 0.6),
  // the drawing half
  rect(520, 200, 280, 440, BP, 0), [560, 600, 640, 680, 720, 760].map((x) => line([[x, 200], [x, 640]], "5C93BC", 1.5)).join(""), [240, 280, 320, 360, 400, 440, 480, 520, 560, 600].map((y) => line([[520, y], [800, y]], "5C93BC", 1.5)).join(""),
  line([[520, 640], [520, 200], [800, 200]], W, 6), rows.map((y) => [560, 640, 720].map((x) => win(x, y, BP, W)).join("")).join(""), line([[500, 200], [500, 640]], W, 0),
  line([[490, 200], [470, 200]], INK, 3), line([[490, 640], [470, 640]], INK, 3), line([[480, 200], [480, 640]], INK, 3),
  // the real half
  rect(800, 200, 280, 440, G), rect(800, 180, 300, 22, INK, 4), rows.map((y, i) => [830, 910, 990].map((x, j) => win(x, y, (i + j) % 3 === 0 ? SUN : MI)).join("")).join(""), rect(800, 584, 280, 56, G2), rect(906, 566, 70, 74, O, 6), circ(962, 606, 5, INK),
  rect(1010, 120, 8, 60, INK), path("M1018 120 L1090 138 L1018 158 Z", O),
  // the clouds it stands on
  [[380, 700, 90], [500, 680, 100], [640, 690, 105], [780, 675, 100], [920, 690, 105], [1060, 680, 100], [1190, 700, 90]].map(([x, y, r]) => circ(x, y, r, W)).join(""), rect(300, 700, 980, 90, W, 45),
  // the two who build
  person(420, 868, { s: 0.98, skin: 3, hair: "bun", shirt: O, pants: INK, helmet: true, left: [-60, -170], right: [78, -190] }), s.paper(440, 610, 150, 110, 4, -5, "DCEAF4"),
  person(1180, 868, { s: 0.98, skin: 1, hair: "short", beard: true, shirt: "3F88C5", pants: INK, helmet: true, vest: true, flip: true, left: [-58, -265], right: [52, -160] })) };

const deck = async (d, sheets) => {
  await d.cover("Going Live", "AWS with Terraform: a house that you can build again", "Welcome. Ask: who has something running in the cloud and no longer knows how it was built?");
  d.part("The plan");
  await d.story("“I do not switch anything off”", { who: "Harish Iyer", role: "Head of Infrastructure", icon: "Desktop", quote: "Eleven servers. The man who clicked them together left in March. I do not know what is connected to what.", facts: [["Question", "Nobody can build it again", "There is no plan, only a photo."], ["Eye", "Nobody can check it", "What changed last Tuesday?"], ["Money", "Nobody dares to delete", "test-new-FINAL costs money each month."]] }, "Every student has clicked in the console by now. For learning that is right. For a client it is a debt.");
  await d.diagram(sheets["loop"], "Four commands: init, plan, apply, destroy. The second one is why people love it. A plan is a promise that you can read.");
  await d.code("One changed word, three things deleted", `  # aws_s3_bucket.notes must be replaced
      ~ bucket = "meridian-first-steps-1234"
              -> "meridian-notes-1234"
>>              # forces replacement

>>Plan: 3 to add, 0 to change, 3 to destroy.`, [["Plus", "+ is new", "Read it."], ["PencilSimple", "~ is changed", "Read what."], ["Warning", "-/+ is deleted and made new", "Stop. Think. With a database this ends careers."]], "This is a real plan from lab 11.1. Always read the last line first.", { size: 14, file: "terraform plan" });
  await d.diagram(sheets["state"], "Tell the story of Rahul: same files, no notebook, a second network, a second everything, and a bill on Wednesday.");
  await d.code("A password that nobody writes down", `>>ephemeral "random_password" "new" {
  length  = 40
}

resource "aws_ssm_parameter" "this" {
  type             = "SecureString"
>>  value_wo         = ephemeral.random_password.new.result
  value_wo_version = var.generation
}`, [["Ghost", "ephemeral", "Exists only while Terraform runs."], ["Key", "_wo, write only", "Handed over to AWS, then forgotten."], ["ArrowsClockwise", "New passwords", "Add one to the version. 23 seconds, 0 errors."]], "Normal resources write the password readable into the state. We searched ours after building 75 things: it is not there.", { size: 14, file: "modules/secrets/main.tf" });
  d.part("The house");
  await d.diagram(sheets["architecture"], "The whole environment on one page. Let the class draw it first, from live/main.tf, then show this.");
  await d.diagram(sheets["network"], "Is the database on the internet? The route table decides, nothing else. And a test checks it at every change.");
  await d.numbers("The notepad that may die", [["1", "look into the database", "for 20 questions about products."], ["19", "answers", "came from the cache."], ["0", "errors", "after we switched the cache off."]], "Remember the failed cache of 2019: the shop stood still because the notepad was gone. One rule: every trouble with the cache means: calculate it yourself.", { say: "A cache may make the shop faster. It must never be able to stop it" });
  await d.diagram(sheets["throwaway"], "A new server asks: which release ran before me? Then it starts this one. 57 seconds, the same 6,000 orders. On AWS add the installation.");
  await d.diagram(sheets["edge"], "Two things to point at: what belongs to one person is never kept, and the last part of the way is not encrypted. We name the gap ourselves, before Meera finds it.");
  d.part("The robot");
  await d.diagram(sheets["pipeline"], "No key in GitHub. If somebody steals all the settings, they have addresses. The file with the release is written last, so there are no half releases.");
  await d.compare("Who may bring out releases?", { icon: "LockOpen", head: "StringLike and a star", items: ["repo:our-company/*", "Every test repository", "Pull requests of strangers", "“But it worked at once”"] }, { icon: "Lock", head: "StringEquals", items: ["One repository, with its number", "One environment, with an approval", "One hour", "One script, no shell"] }, "This is the most important line of the module. A name can be given to somebody else, a number never.");
  await d.diagram(sheets["release"], "Kubernetes says that the programs are well. Only a visit says that the shop is well. So the script visits the pages like a customer.");
  await d.steps("A database change that you can undo", [["Plus", "Add", "The new column. The old version does not see it."], ["PencilSimple", "Write both", "New code fills the old and the new one."], ["Copy", "Copy", "The old values, in small portions."], ["Clock", "Wait", "Some weeks, until nobody wants to go back."], ["Trash", "Remove", "Only now the old column."]], "Code goes back in seconds, data does not. After each step: does the version before still work?", { sub: "Every step fits both versions" });
  d.part("The money");
  await d.chart(sheets["cost"], [["Database", "Not the servers", "The database is the biggest item."], ["Truck", "In the hot week", "CloudFront wins: 302 million requests."], ["MapPin", "Mumbai", "Servers 5% more, database 42% more."]], "Prices of December 2026, training data. Every price has a source and a date in the Excel file. Say about 900, not 906.45.");
  await d.story("Ten minutes with the CTO", { who: "Daniel Fernandes", role: "CTO", icon: "UserCircle", quote: "What will it cost, what will it cost in November, and what are you not telling me?", facts: [["Coins", "13 paise per order", "Everybody understands this number."], ["Scales", "Two ways, one recommendation", "Second copy: 134 dollars. One minute dark: 207."], ["Users", "Not on the bill", "The people. Often the biggest number."]] }, "Play it in class. Interrupt after 90 seconds: the number, please. Then stay silent for ten seconds.");
  await d.diagram(sheets["eks"], "Everybody has EKS is not a reason. Write down the moment at which today's decision becomes wrong.");
  await d.closing("What to remember", [["ListChecks", "Read the last line of the plan first"], ["Notebook", "The state in a bucket, without secrets"], ["HardDrives", "Data, programs, knowledge: not on the server"], ["Envelope", "A letter instead of a key"], ["ArrowUUpLeft", "Going back is a normal release"], ["Coins", "A number per order, and a recommendation"]], "Lab 11.1: Your first plan", "Labs 11.1 and 11.2 need no account. The real afternoon costs about a dollar. Clean up on the same day!");
};
module.exports = { sheets, scenes, deck, book: { mark: "M11", title: "Going Live", sub: "AWS with Terraform: a house that you can build again" } };
