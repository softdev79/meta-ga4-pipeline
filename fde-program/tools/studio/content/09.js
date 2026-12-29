// Module 9: pictures, slides and handbook. See ../README.md for the language used here.
const { Sheet, talk } = require("../lib/sheet"); const { bars, groups, lines } = require("../lib/chart"); const s = require("../lib/scene");
const REF = "M09|Linux and networks"; const sheets = {};
const { G, O, INK, SL, MI, W, G2, G3, G4, SUN, BOX, GREY, rect, circ, path, line, text, map, person, rack, tree, paper } = s;

const branch = (sh, id, x, y, head, icon, kind) => sh.box(id, x, y, 4.4, 1.05, head, { icon, kind });
sheets["tree"] = new Sheet(REF, "The seven branches", "There is no C: and no D:. Everything hangs on one tree", 6)
  .box("r", 0.3, 2.45, 1.7, 1.1, "/", { kind: "dark", align: "center", size: 34 })
  .box("etc", 3.5, 0.3, 5.0, 1.0, "/etc\nsettings of the whole system", { icon: "Gear", kind: "main" })
  .box("var", 3.5, 1.7, 5.0, 1.0, "/var\nlogs, databases: full disk? Look here", { icon: "Database", kind: "hot" })
  .box("home", 3.5, 3.1, 5.0, 1.0, "/home\nthe people", { icon: "UsersThree", kind: "soft" })
  .box("srv", 3.5, 4.5, 5.0, 1.0, "/srv and /opt\nwhat the company installed itself", { icon: "Storefront", kind: "main" })
  .box("usr", 9.6, 0.3, 5.0, 1.0, "/usr\nprograms. Nobody changes them by hand", { icon: "Package", kind: "soft" })
  .box("tmp", 9.6, 1.7, 5.0, 1.0, "/tmp\ncan be gone tomorrow", { icon: "Trash", kind: "soft" })
  .box("proc", 9.6, 3.1, 5.0, 1.0, "/proc\na window into the running system", { icon: "Eye", kind: "soft" })
  .arrow("r.right>etc.left", "").arrow("r.right>var.left", "").arrow("r.right>home.left", "").arrow("r.right>srv.left", "");
sheets["pipe"] = new Sheet(REF, "Five small tools make one answer", "Which visitors sent the most requests? 24,385 lines go in, five come out", 4.4)
  .box("a", 0.2, 1.3, 2.3, 1.3, "cut\nonly the address", { icon: "Scissors", kind: "main" })
  .box("b", 3.3, 1.3, 2.3, 1.3, "sort\nequal ones together", { icon: "SortAscending", kind: "main" })
  .box("c", 6.4, 1.3, 2.3, 1.3, "uniq -c\ncount them", { icon: "Hash", kind: "main" })
  .box("d", 9.5, 1.3, 2.3, 1.3, "sort -rn\nlargest first", { icon: "SortDescending", kind: "main" })
  .box("e", 12.6, 1.3, 2.2, 1.3, "head -5\nfive lines", { icon: "ListNumbers", kind: "hot" })
  .arrow("a>b", "").arrow("b>c", "").arrow("c>d", "").arrow("d>e", "")
  .text(0.2, 3.1, 14.4, "cut -d' ' -f1 access.log | sort | uniq -c | sort -rn | head -5", { size: 22, color: "0B5D45", bold: true });
sheets["rights"] = new Sheet(REF, "How to read the nine letters", "rw- r-- r--   Three groups of three. Read is 4, write is 2, execute is 1", 5.6)
  .box("a", 0.3, 0.6, 4.4, 1.9, "rw-  =  6\nThe owner\nmay read and write", { icon: "User", kind: "main" })
  .box("b", 5.3, 0.6, 4.4, 1.9, "r--  =  4\nThe group\nmay read", { icon: "UsersThree", kind: "soft" })
  .box("c", 10.3, 0.6, 4.4, 1.9, "r--  =  4\nAll others\nmay read, too!", { icon: "Globe", kind: "hot" })
  .box("d", 0.3, 3.3, 3.3, 1.5, "600\nsecrets, keys", { icon: "Key", kind: "plain" }).box("e", 4.0, 3.3, 3.3, 1.5, "640\nsettings", { icon: "Gear", kind: "plain" }).box("f", 7.7, 3.3, 3.3, 1.5, "755\nprograms, folders", { icon: "Folder", kind: "plain" }).box("g", 11.4, 3.3, 3.3, 1.5, "777\na mistake", { icon: "Warning", kind: "bad" });
sheets["exposure"] = bars(REF, "How open is the barn door?", "Marks of systemd for the same shop. 10 is an open barn, 0 is a safe", { unit: "", left: 5.0, rows: [["Started without any fence", 9.6, "hot"], ["The first six lines", 8.1], ["Two more lines", 4.3], ["Our solution", 3.5]] });
sheets["network"] = new Sheet(REF, "Meridian’s network", "Lab 9.3. Seven computers on your laptop, and the internet in the middle", 6.2)
  .box("v", 0.2, 0.9, 2.7, 1.2, "Visitor\n198.51.100.10", { icon: "User", kind: "plain" })
  .box("i", 0.2, 3.9, 2.7, 1.2, "Office Pune\n203.0.113.20", { icon: "Buildings", kind: "soft" })
  .box("l", 4.6, 4.6, 3.1, 1.2, "Old SQL Server\n192.168.10.5 :1433", { icon: "HardDrives", kind: "plain" })
  .box("n", 4.6, 0.9, 2.3, 1.2, "Internet", { icon: "Globe", kind: "dark" })
  .zone("Cloud 10.20.0.0/16", 8.5, 0.2, 6.4, 5.7, "mint")
  .box("e", 9.0, 0.9, 2.3, 1.2, "Router\n203.0.113.10", { icon: "ArrowsSplit", kind: "hot" })
  .box("w", 12.2, 0.9, 2.5, 1.2, "web\n10.20.1.10 :8000", { icon: "Storefront", kind: "main" })
  .box("d", 12.2, 3.9, 2.5, 1.2, "db\n10.20.2.10 :5432", { icon: "Database", kind: "main" })
  .arrow("v<>n", "").arrow("n<>e", "").arrow("e<>w", "").arrow("e.bottom>d.left", "", {}).arrow("i.right>n.bottom", "").arrow("i.right>l.left", "");
sheets["layers"] = new Sheet(REF, "Seven questions, one after the other", "Where the first “no” stands, there you search", 6.2)
  .box("a", 0.2, 0.3, 7.0, 0.95, "1  Does it have an address?\nip -br addr", { icon: "IdentificationCard", kind: "main" }).box("b", 0.2, 1.45, 7.0, 0.95, "2  Does it know the way?\nip route get ADDRESS", { icon: "Signpost", kind: "main" }).box("c", 0.2, 2.6, 7.0, 0.95, "3  Does the other side answer?\nping -c1 ADDRESS", { icon: "WaveSine", kind: "main" }).box("d", 0.2, 3.75, 7.0, 0.95, "4  Is the name right?\ndig +short NAME", { icon: "BookOpen", kind: "main" })
  .box("e", 7.8, 0.3, 7.0, 0.95, "5  Does a program listen, and for whom?\nss -tln   (over there)", { icon: "Ear", kind: "main" }).box("f", 7.8, 1.45, 7.0, 0.95, "6  Does the door open?\nnc -zv NAME PORT", { icon: "Door", kind: "hot" }).box("g", 7.8, 2.6, 7.0, 0.95, "7  Is the answer sensible?\ncurl -v, psql", { icon: "ChatText", kind: "main" })
  .box("h", 7.8, 3.75, 3.35, 1.6, "Refused, at once\nnobody listens there", { icon: "XCircle", kind: "soft" }).box("k", 11.45, 3.75, 3.35, 1.6, "Timed out\nsomebody throws it away", { icon: "Clock", kind: "bad" });
sheets["audit"] = bars(REF, "Before and after", "Findings of audit.sh on shop-1", { unit: "", left: 5.4, rows: [["As we found it", 12, "hot"], ["After harden.sh", 4], ["After asking Harish", 0]] });
sheets["backup"] = new Sheet(REF, "Backup, with proof", "The name is given at the end, and old ones are deleted last", 5.2)
  .box("a", 0.2, 1.1, 2.5, 1.4, "Copy\nwith the tool of the database", { icon: "Copy", kind: "main" })
  .box("b", 3.3, 1.1, 2.5, 1.4, "Restore it\nat once", { icon: "ArrowUUpLeft", kind: "hot" })
  .box("c", 6.4, 1.1, 2.5, 1.4, "Count\n12,000 = 12,000", { icon: "Hash", kind: "main" })
  .box("d", 9.5, 1.1, 2.3, 1.4, "Seal, give the name", { icon: "SealCheck", kind: "main" })
  .box("e", 12.4, 1.1, 2.4, 1.4, "Delete the oldest", { icon: "Trash", kind: "soft" })
  .box("x", 3.3, 3.5, 5.6, 1.1, "Different? Stop. The old ones stay", { icon: "Warning", kind: "bad" })
  .box("s", 9.5, 3.5, 5.3, 1.1, "Second place: S3\nmay add, may not delete", { icon: "Cloud", kind: "dark" })
  .arrow("a>b", "").arrow("b>c", "").arrow("c>d", "").arrow("d>e", "").arrow("c.bottom>x.top", "", { kind: "hot", dash: true }).arrow("d.bottom>s.top", "");
sheets["aws"] = new Sheet(REF, "A real network", "Lab 9.5. No port is open, and still you have a terminal", 6.2)
  .box("y", 0.2, 0.9, 2.5, 1.2, "You\nin the browser", { icon: "User", kind: "plain" })
  .box("sm", 0.2, 3.5, 2.5, 1.3, "Session Manager", { icon: "Terminal", kind: "dark" })
  .zone("VPC 10.20.0.0/16", 4.0, 0.2, 7.2, 5.8, "mint")
  .zone("public 10.20.1.0/24", 4.4, 0.8, 6.4, 1.9, "white").zone("private 10.20.11.0/24", 4.4, 3.4, 6.4, 2.2, "white")
  .box("r", 6.2, 1.3, 3.2, 1.15, "Router\nhides the others (NAT)", { icon: "ArrowsSplit", kind: "hot" })
  .box("p", 6.2, 4.05, 3.2, 1.2, "Private server\nshop and backup", { icon: "Lock", kind: "main" })
  .box("in", 12.4, 1.25, 2.4, 1.2, "Internet", { icon: "Globe", kind: "dark" })
  .box("s3", 12.4, 4.05, 2.4, 1.2, "Backups in S3\nadd only", { icon: "Archive", kind: "soft" })
  .arrow("y>sm", "").arrow("p.top>r.bottom", "").arrow("r>in", "").arrow("p>s3", "").arrow("p.left>sm.right", "");

// below the ground: what lies under the shop
const cable = (x1, x2, y, c) => line([[x1, y], [x2, y]], c, 14);
const scenes = { cover: s.scene(map({ seed: 9, ground: 420, floor: "C9B79A" }),
  rect(0, 420, 1600, 480, "8A6F4D"), rect(0, 420, 1600, 26, G2),
  // the shop above
  rect(960, 200, 330, 220, W, 6), rect(940, 170, 370, 60, O, 8), text(1125, 211, "MERIDIAN", 30, INK), rect(990, 270, 110, 90, MI, 4), rect(1150, 270, 90, 150, G, 4), circ(1226, 348, 6, SUN),
  tree(1420, 420, 1.0), tree(190, 420, 1.1),
  // the tunnel
  rect(330, 500, 1010, 330, "2A3B4A", 30), rect(350, 520, 970, 290, "35495A", 24),
  cable(350, 1320, 560, O), cable(350, 1320, 590, SUN), cable(350, 1320, 620, G3),
  rack(1080, 800, 110, 5), rack(1200, 800, 110, 5),
  rect(1118, 420, 18, 140, O), 
  // the ladder and the person with the lamp
  rect(520, 380, 10, 420, GREY), rect(590, 380, 10, 420, GREY), ...[410, 460, 510, 560, 610, 660, 710, 760].map((y) => rect(520, y, 80, 9, GREY)), rect(490, 408, 140, 16, INK, 6),
  path("M800 610 L1080 540 L1080 800 L800 640 Z", "FBD38A", 'opacity="0.35"'),
  person(720, 800, { s: 0.84, skin: 3, hair: "short", shirt: G2, helmet: true, right: [92, -205], left: [-60, -150] }), rect(788, 612, 34, 20, INK, 4),
  person(420, 418, { s: 0.7, skin: 2, hair: "short", shirt: "3F88C5", beard: true, right: [66, -190], left: [-50, -120] }), paper(478, 232, 80, 62, 0, 4, SUN), text(518, 272, "shop-1", 20, INK),
  text(180, 700, "/etc  /var  /srv", 26, "D8C6A6"), text(1450, 640, "10.20.1.0/24", 26, "D8C6A6")) };

const deck = async (d, sheets) => {
  await d.cover("Prepping the Ground", "Linux, networking and shell: what lies under everything else", "Welcome. Ask who has ever been afraid of a black window with white letters. After this module nobody is.");
  d.part("The unknown server");
  await d.story("“It works. Mostly.”", { who: "Harish Iyer", role: "Head of Infrastructure", icon: "NoteBlank", quote: "The person who set it up left in 2024. Be careful, it earns money.", facts: [["Eye", "Ten minutes", "Only commands that read. Then a page that did not exist before."], ["Ear", "Port 9000", "Open for everybody, “for a minute”, since 2023."], ["Question", "Who else?", "A second root, and nobody knows why."]] }, "Every FDE stands in front of such a server. The first rule is not to be a hero.");
  await d.diagram(sheets["tree"], "Settings: etc. Full disk: var. What the company has installed: srv and opt. That is enough for the first month.");
  await d.diagram(sheets["pipe"], "Build it step by step in front of the class. After each pipe look at the output. Let somebody forget the sort.");
  await d.numbers("One log, one minute, no dashboard", [["24,385", "requests", "On one Friday."], ["1.7 s", "the slowest page", "The key numbers for Priya."], ["339", "wrong passwords", "From one address."], ["1", "right one", "Then they were in. Call Meera now."]], "Priya only asked why it was slow. The most important line was one that nobody had asked for.", { say: "Reading a log is worth it even if you search for something else" });
  await d.diagram(sheets["rights"], "Let them calculate 750 and 660. Then the story of cleanup.sh: 777, and root starts it every ten minutes.");
  d.part("Programs that stay");
  await d.code("From a loan to a service", `[Service]
EnvironmentFile=/srv/shop/shop.env
ExecStart=/usr/bin/python3 /srv/shop/shop.py
>>Restart=on-failure
>>RestartSec=2

DynamicUser=yes
ProtectSystem=strict
NoNewPrivileges=yes`, [["ArrowsClockwise", "It comes back", "Crash at 09:22:51, running again two seconds later."], ["Hand", "But not for ever", "Five crashes in a minute: a person must look."], ["ShieldCheck", "A fence", "Who takes over the shop is still only the shop."]], "Somebody typed python3 shop.py in a terminal. In May the power went out, and the shop was away for a day.", { size: 14, file: "/etc/systemd/system/shop.service" });
  await d.chart(sheets["exposure"], [["ShieldCheck", "Six easy lines", "nearly never break anything."], ["Scales", "Two strong ones", "Capabilities and system calls."], ["Wrench", "One at a time", "and check in between."]], "The mark is not everything, but it shows the direction. Ssh and cron have 9.6, too.");
  d.part("The network");
  await d.diagram(sheets["network"], "The parcel: nobody knows the whole way, each one knows the next. Point at the router: out yes, in no.");
  await d.diagram(sheets["layers"], "The most important slide of the module. Learn the order by heart, for the night. The difference between refused and timed out saves hours.");
  await d.compare("“The database does not answer”", { icon: "ChatText", head: "Three teams, three truths", items: ["Database: it is running", "Web: we changed nothing", "Network: all is well"] }, { icon: "MagnifyingGlass", head: "One line", items: ["Name right, ping right, port timed out", "Firewall: 10.20.11.0/24", "The web server lives in 10.20.1.0/24"] }, "A one too many, typed at eleven o'clock. Nobody lied. Nobody had an order.");
  d.part("Doors and nights");
  await d.chart(sheets["audit"], [["Eye", "Show it first", "The dry run changes nothing."], ["Robot", "Machines do the rules", "keys only, closed ports, updates."], ["User", "People the exceptions", "Whom would you ask about “support2”?"]], "Measure, change, measure again. The second run says: nothing to do.", { title: "Twelve findings, then none" });
  await d.cards("A script for the night", [["Stop", "Stop at an error", "set -Eeuo pipefail. Bash itself just goes on."], ["Broom", "Clean up", "A trap runs at the end, also after a crash."], ["LockKey", "Only one", "flock, or in the evening there are nine."], ["Eye", "Show first", "A dry run for everything that deletes."], ["ArrowsClockwise", "Twice is harmless", "The second run finds nothing to do."], ["Hash", "End with a number", "Not 0 means: tell somebody."]], "shellcheck finds most mistakes. Show the line rm -rf /data/$foldr/* with and without -u.", { columns: 3, hot: 0 });
  await d.diagram(sheets["backup"], "Nobody needs a backup. Everybody needs a restore. Ask: when did you last bring back a file?");
  await d.compare("Who hears it?", { icon: "BellSlash", head: "cron, 2021", items: ["Output goes into a mailbox nobody reads", "Server was off: bad luck", "The backup has been failing for weeks"] }, { icon: "Bell", head: "Timer and health check", items: ["Fails: a message with the last log lines", "Server was off: it catches up", "Newest backup older than 26 hours: alarm"] }, "The most dangerous failure is the job that never started. Something must watch the silence.");
  await d.diagram(sheets["aws"], "Lab 9.5. The private server calls Session Manager from inside. The thief with all rights on this server cannot delete a single backup.");
  await d.closing("What to remember", [["Eye", "Ten minutes only reading, then a page"], ["Key", "777 is never the answer"], ["ListNumbers", "Seven questions, from bottom to top"], ["Clock", "Refused: nobody listens. Timed out: thrown away"], ["ArrowsClockwise", "Show first, and twice must not hurt"], ["ArrowUUpLeft", "Only a restore proves a backup"]], "Lab 9.1: The Linux gym", "24 tasks, half an hour a day. The next module puts all this into containers.");
};
module.exports = { sheets, scenes, deck, book: { mark: "M09", title: "Prepping the Ground", sub: "Linux, networking and shell: what lies under everything else" } };
