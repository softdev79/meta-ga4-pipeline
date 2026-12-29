// Module 13: pictures, slides and handbook. See ../README.md for the language used here.
const { Sheet, talk } = require("../lib/sheet"); const { bars, groups } = require("../lib/chart"); const s = require("../lib/scene");
const REF = "M13|Security"; const sheets = {};
const { G, O, INK, SL, MI, W, G2, G3, SUN, rect, circ, path, text, map, person, tree, cloud, flag, paper } = s;

sheets["trust-lines"] = new Sheet(REF, "Where trust changes", "Each arrow that crosses an orange line can lie to you", 6.0)
  .box("c", 0.2, 0.4, 3.0, 1.2, "Customers\nand curious ones", { icon: "Users", kind: "plain" }).box("m", 0.2, 2.3, 3.0, 1.2, "E-mails, files\ntexts for the AI", { icon: "Envelope", kind: "plain" }).box("p", 0.2, 4.2, 3.0, 1.2, "Partners\npayment messages", { icon: "Bank", kind: "plain" })
  .box("a", 6.0, 0.4, 3.0, 1.2, "Our API\nchecks everything", { icon: "ShieldCheck", kind: "main" }).box("g", 6.0, 2.3, 3.0, 1.2, "The agent\nonly small rights", { icon: "Robot", kind: "main" }).box("w", 6.0, 4.2, 3.0, 1.2, "Payment door\nchecks the seal", { icon: "SealCheck", kind: "main" })
  .box("d", 11.6, 1.35, 3.2, 1.3, "Database", { icon: "Database", kind: "dark" }).box("k", 11.6, 4.2, 3.2, 1.2, "GitHub, people\nmay change things", { icon: "UserGear", kind: "plain" })
  .line([[4.1, 0.1], [4.1, 5.7]], { kind: "hot", dash: true }).line([[10.3, 3.35], [14.9, 3.35]], { kind: "hot", dash: true })
  .arrow("c>a", "").arrow("m>g", "").arrow("p>w", "").arrow("a.right>d.left", "", { via: [[10.2, 1.0], [10.2, 2.0]] }).arrow("g.right>d.left", "", { via: [[10.2, 2.9], [10.2, 2.0]] }).arrow("k.top>d.bottom", "")
  .num(1, 4.6, 1.0).num(2, 4.6, 2.9).num(3, 4.6, 4.8).num(4, 13.8, 3.8);
sheets["ssrf"] = talk(new Sheet(REF, "Our server goes shopping for the thief", "It can reach places that the thief cannot reach"), [["t", "The thief", "Detective", "hot"], ["p", "Our portal", "Storefront"], ["k", "169.254.169.254", "Key", "dark"]],
  [["t>p", "“My logo is at 169.254.169.254”"], ["p>k", "give me the picture"], ["k->p", "the keys of this server"], ["p->t", "here is your picture", "hot"], ["=t,p", "Now the thief is our server", "hot"]], { gap: 0.8 });
sheets["blast"] = new Sheet(REF, "What a stolen key opens", "The same theft, on two different days of your career", 5.8)
  .box("a", 0.3, 1.1, 3.2, 1.3, "Old key\nadministrator", { icon: "Key", kind: "hot" }).box("b", 0.3, 4.0, 3.2, 1.3, "Role\nsmall rights", { icon: "Key", kind: "main" })
  .zone("The whole account", 5.6, 0.3, 9.1, 2.8, "hot").box("d", 5.9, 1.15, 2.7, 1.2, "Data\nall of it", { icon: "Database", kind: "plain" }).box("s", 8.8, 1.15, 2.7, 1.2, "Servers\nin 20 regions", { icon: "HardDrives", kind: "plain" }).box("t", 11.7, 1.15, 2.7, 1.2, "Traces\nswitched off", { icon: "Eye", kind: "plain" })
  .zone("One bucket", 5.6, 3.6, 3.6, 2.0, "mint").box("e", 5.9, 4.1, 3.0, 1.1, "One folder", { icon: "Folder", kind: "plain" })
  .arrow("a.right>d.left", "").arrow("b.right>e.left", "").text(9.8, 4.2, 4.8, "A disaster became an incident", { size: 22, bold: true });
sheets["passport"] = new Sheet(REF, "An envelope without looking at the face", "Both lines are encrypted. Only one goes to the right person", 5.6)
  .box("u", 0.2, 2.0, 3.2, 1.5, "Our program\nwith the password", { icon: "Cube", kind: "main" })
  .box("i", 10.9, 0.5, 3.9, 1.5, "The impostor\nsigned by himself", { icon: "Detective", kind: "hot" }).box("r", 10.9, 3.5, 3.9, 1.5, "The database\nsigned by the office", { icon: "Database", kind: "dark" })
  .arrow("u.top>i.left", "sslmode=require", { via: [[1.8, 1.25]], kind: "hot" }).arrow("u.bottom>r.left", "sslmode=verify-full", { via: [[1.8, 4.25]], kind: "main" })
  .text(4.6, 1.55, 5.6, "asks only: “encrypted?”", { size: 20, color: SL }).text(4.6, 4.55, 5.6, "asks: “encrypted? And who are you?”", { size: 20, color: SL });
sheets["pinning"] = new Sheet(REF, "A name can be moved, a fingerprint cannot", "March 2026: the scanner itself was poisoned", 5.6)
  .box("n", 0.2, 0.7, 4.0, 1.4, "Name\nscanner:v0.69", { icon: "Tag", kind: "plain" }).box("f", 0.2, 3.5, 4.0, 1.4, "Fingerprint\nsha256:6c905f…", { icon: "Fingerprint", kind: "main" })
  .box("g", 10.6, 3.5, 4.1, 1.4, "The good program", { icon: "ShieldCheck", kind: "main" }).box("b", 10.6, 0.7, 4.1, 1.4, "The poisoned one", { icon: "Bug", kind: "hot" })
  .arrow("n>b", "since last night", { kind: "hot" }).arrow("f>g", "always").arrow("n.bottom>g.left", "until yesterday", { dash: true, via: [[2.2, 2.8], [8.6, 2.8], [8.6, 4.2]] });
sheets["denied"] = bars(REF, "A quiet week and a loud evening", "Calls of one old user per day. You need no list of bad addresses to see it", { unit: "", left: 2.6, rows: [["10 Dec", 3], ["11 Dec", 3], ["12 Dec", 3], ["13 Dec", 3], ["14 Dec", 3], ["15 Dec", 3], ["16 Dec", 42, "hot"]] });
sheets["first-hour"] = new Sheet(REF, "The first hour", "Write down the time at each step", 5.4)
  .box("a", 0.2, 0.6, 3.2, 1.5, "1 Is it real?\ntell three people", { icon: "MagnifyingGlass", kind: "main" }).box("b", 5.0, 0.6, 3.6, 1.5, "2 Close the doors\nkeys, then servers", { icon: "LockKey", kind: "hot" }).box("c", 10.4, 0.6, 4.3, 1.5, "3 Keep the evidence\nlabel, copy, isolate", { icon: "Camera", kind: "main" })
  .box("d", 10.4, 3.4, 4.3, 1.5, "4 What did they leave?\nkeys, users, servers", { icon: "Bug", kind: "hot" }).box("e", 5.0, 3.4, 3.6, 1.5, "5 What was taken?\nexact, or “counting”", { icon: "Files", kind: "main" }).box("f", 0.2, 3.4, 3.2, 1.5, "6 Hand over\nfive sentences", { icon: "Handshake", kind: "main" })
  .arrow("a>b", "").arrow("b>c", "").arrow("c>d", "").arrow("d>e", "").arrow("e>f", "");
sheets["clocks"] = new Sheet(REF, "Two clocks", "They start when you notice, not when you understand", 5.0)
  .line([[1.4, 1.6], [14.4, 1.6]], { kind: "plain", end: true })
  .box("n", 0.2, 0.9, 3.0, 1.4, "We noticed\nFriday 06:25", { icon: "Bell", kind: "hot" }).box("c", 5.4, 0.9, 3.6, 1.4, "CERT-In\nFriday 12:25", { icon: "Clock", kind: "main" }).box("d", 11.0, 0.9, 3.2, 1.4, "The details\nMonday 06:25", { icon: "ClipboardText", kind: "main" })
  .text(3.4, 2.6, 5.6, "**6 hours**: what you know until now", { size: 20 }).text(9.6, 2.6, 5.2, "**72 hours**: Data Protection Board", { size: 20 })
  .box("p", 0.2, 3.4, 8.8, 1.1, "At once: a first message to the Board and to the people concerned", { icon: "Megaphone", kind: "soft" });
sheets["evidence"] = new Sheet(REF, "Where the evidence comes from", "You have collected it for sixteen months", 5.8)
  .box("a", 0.2, 0.4, 4.2, 1.2, "Module 3\ntests with two people", { icon: "Flask", kind: "soft" }).box("b", 0.2, 2.2, 4.2, 1.2, "Module 8\nregister of the AI", { icon: "Robot", kind: "soft" }).box("c", 0.2, 4.0, 4.2, 1.2, "Module 11\nplan, costs, rights", { icon: "Cloud", kind: "soft" })
  .box("r", 6.2, 1.9, 3.0, 1.8, "Readiness review\nclaim, proof, date", { icon: "ClipboardText", kind: "main" })
  .box("d", 10.8, 0.4, 4.0, 1.2, "Module 12\nrestore, game day", { icon: "Timer", kind: "soft" }).box("e", 10.8, 2.2, 4.0, 1.2, "Module 13\naudit, scan, drill", { icon: "ShieldCheck", kind: "soft" }).box("f", 10.8, 4.0, 4.0, 1.2, "The green pen", { icon: "Signature", kind: "hot" })
  .arrow("a.right>r.top", "").arrow("b>r", "").arrow("c.right>r.bottom", "").arrow("d.left>r.top", "", { via: [[7.7, 1.0]] }).arrow("e>r", "").arrow("r.bottom>f.left", "", { kind: "hot", from: 0.75, via: [[8.45, 4.6]] });

const crenel = (x, y, w, n, color) => Array.from({ length: n }, (_, i) => rect(x + i * (w / n), y - 26, (w / n) * 0.6, 28, color)).join("");
const star = (x, y) => circ(x, y, 2.6, "DDE8F2"); const torch = (x, y) => rect(x - 5, y, 10, 56, "6B4A2F", 3) + path(`M${x} ${y - 46} C${x + 24} ${y - 14} ${x + 14} ${y + 6} ${x} ${y + 6} C${x - 14} ${y + 6} ${x - 24} ${y - 14} ${x} ${y - 46} Z`, O) + path(`M${x} ${y - 24} C${x + 11} ${y - 8} ${x + 7} ${y + 4} ${x} ${y + 4} C${x - 7} ${y + 4} ${x - 11} ${y - 8} ${x} ${y - 24} Z`, SUN);
const scenes = { cover: s.scene(rect(0, 0, 1600, 900, "223A54"), ...[[90, 90], [250, 170], [420, 60], [560, 150], [980, 70], [1100, 170], [1450, 210], [1540, 80], [700, 50], [330, 260]].map((p) => star(...p)), circ(1290, 130, 52, "F6E3B4"), circ(1312, 118, 46, "223A54"),
  path("M0 640 Q300 560 620 620 T1200 600 T1600 630 L1600 900 L0 900 Z", "1D4A45"), rect(0, 740, 1600, 160, "2E5E50"),
  // towers and wall
  rect(300, 420, 1000, 330, "5C6F80"), crenel(300, 420, 1000, 14, "5C6F80"), rect(230, 270, 180, 480, "6E8192"), crenel(218, 270, 204, 5, "6E8192"), rect(1190, 270, 180, 480, "6E8192"), crenel(1178, 270, 204, 5, "6E8192"),
  rect(620, 330, 360, 420, "7A8D9D"), crenel(606, 330, 388, 7, "7A8D9D"), flag(800, 304, 150, O),
  rect(300, 360, 36, 60, "2A3B4A", 18), rect(1262, 360, 36, 60, SUN, 18), rect(676, 380, 34, 58, SUN, 17), rect(890, 380, 34, 58, SUN, 17),
  // the gate with a light behind it
  path("M690 750 L690 590 Q800 480 910 590 L910 750 Z", "20303F"), path("M706 750 L706 598 Q800 504 894 598 L894 750 Z", "F2C878"), ...[738, 780, 822, 864].map((x) => rect(x - 5, 540, 10, 130, "3A2C20")), rect(706, 588, 188, 10, "3A2C20"), rect(706, 636, 188, 10, "3A2C20"),
  torch(646, 500), torch(954, 500), path("M640 900 L700 750 L900 750 L960 900 Z", "8A7A5C"),
  // the watch, the visitor, the shadow
  person(1010, 850, { s: 0.98, skin: 2, hair: "bun", dress: G, left: [-92, -170], right: [48, -110], lanyard: true }), paper(846, 640, 84, 104, 4, -4), path("M930 706 L972 672 L978 679 L938 712 Z", G3),
  person(560, 860, { s: 0.98, skin: 3, hair: "curly", shirt: O, pants: INK, right: [84, -190], left: [-50, -120], bag: true }),
  path("M1180 740 q18 -86 62 -92 q46 6 60 92 Z", "17293B"), circ(1243, 640, 25, "17293B"), circ(1236, 638, 3.6, SUN), circ(1250, 638, 3.6, SUN)) };

const deck = async (d, sheets) => {
  await d.cover("Enterprise Sign-Off", "Security hardening and incident response", "Welcome. Ask: who has already left a key under the mat, for a minute? Today we look under all mats. And everything here is allowed only on your own systems or with written permission. Say this sentence twice.");
  d.part("Think like a thief");
  await d.story("The green pen", { who: "Meera Nair", role: "Information security", icon: "ShieldCheck", quote: "I do not ask if it is safe. Who could come in, and how would you notice?", facts: [["PencilLine", "Draw it", "One picture, all doors, red lines where trust changes."], ["Question", "Six questions", "For each arrow that crosses a line."], ["Scales", "Easy times bad", "Nines and sixes first. The rest is written down."]] }, "Let a student play Meera and ask 'What could go wrong?' about the dashboard. Collect the answers. Most will say 'hackers'. Ask on: which, what do they want, how do they get in?");
  await d.diagram(sheets["trust-lines"], "Walk along arrow 1 with the six questions of STRIDE. Then arrow 2, the texts for the AI: nobody thinks of this one. Arrow 4 are our own people and GitHub.");
  await d.cards("Ten holes, three patterns", [["Terminal", "Data becomes a command", "SQL, scripts, paths, addresses. Keep data as data."], ["UserCheck", "Nobody asked", "Is this yours? May you change this? How often?"], ["LockKeyOpen", "Secrets that are none", "Fast passwords, a weak seal, a debug page."]], "All ten holes of the portal fall into these three groups. Show attack 1 live: neha, apostrophe, two dashes. Then ask: who is guilty, the visitor or the program?", { columns: 3, hot: 1 });
  await d.code("The most frequent hole", `# before: logged in is enough
rows = sql("SELECT * FROM invoices"
           " WHERE id = ?", id)

# after: and is it yours?
rows = sql("SELECT * FROM invoices"
>>           " WHERE id = ? AND user_id = ?",
           id, user["id"])`, [["MagnifyingGlass", "No scanner finds it", "Technically everything is right."], ["Users", "A test with two people", "finds it at once."], ["EyeSlash", "404 for both", "“Not there” and “not yours” sound the same."]], "Asha opens invoice 102, and it belongs to Ravi. Let the class say in one sentence what was forgotten.", { size: 14, file: "leaky-portal/portal.py" });
  await d.diagram(sheets["ssrf"], "In 2019 a big American bank lost the data of about 100 million people in this way. Three walls: only outside addresses, IMDSv2, small rights of the role. Never let everything depend on one wall.");
  d.part("Keys and envelopes");
  await d.diagram(sheets["blast"], "A key will be stolen one day. The only question is what it opens. Compare the stolen user of the drill: ListUsers denied, StopLogging denied.");
  await d.diagram(sheets["passport"], "Run tls.py live if you have Docker. The impostor says: of course we are encrypted, and now your password please. Ask who has ever written verify=False.");
  await d.steps("You have pushed a key", [["Prohibit", "Switch it off", "Now. Before anything else."], ["Eye", "Look", "What was done with it in the meantime?"], ["Key", "New one", "Better: a role, no key at all."], ["Broom", "Tidy up", "The history. Only cosmetics."]], "In our drill it takes nine minutes from the push to the first call. People tidy up first because it is embarrassing. Every minute with a valid key is a gift.", { sub: "Nine minutes from the push to the first visitor" });
  await d.diagram(sheets["pinning"], "Tell the story of Trivy in March 2026. The scanner may read everything, every night, in thousands of companies. That is why it was attacked. Look for @v4 in your own pipelines.");
  d.part("The first hour");
  await d.chart(sheets["denied"], [["Question", "Not “bad?”", "But: is this normal?"], ["Key", "New keys", "On a normal day: none."], ["CloudRain", "wp-login.php", "240 visits, always 404. That is only rain."]], "Three calls each night, for years, and then 42 in one day. Ask the class which alarm would have been the simplest one.");
  await d.diagram(sheets["first-hour"], "Compare with an outage: somebody is on the other side, you need evidence, and quiet does not mean over. The second key under the mat is step four, and it is the one that most people forget.");
  await d.compare("What to do with a stolen key", { icon: "Trash", head: "Delete and forget", items: ["The evidence is gone", "No way back if you were wrong", "Short-lived keys still work", "The second key stays"] }, { icon: "LockKey", head: "Switch off and look", items: ["You see when it was last used", "Can be switched on again", "“Deny everything” on the user", "Search for all that was made"] }, "Switch off, do not delete. And tell Harish before his nightly export fails.");
  await d.diagram(sheets["clocks"], "Not legal advice. The engineer delivers facts, Meera and the lawyer report. The rules of the DPDP Act for breaches apply from about May 2027.");
  await d.compare("Two letters to the customers", { icon: "MaskSad", head: "Hiding", items: ["“We take security very seriously”", "“May potentially”", "“Certain information”", "Nobody knows what to do"] }, { icon: "ChatText", head: "Helping", items: ["What was taken, and when", "What was not taken", "What could happen now", "Whom you can call"] }, "Read both letters of lesson 13.8 aloud. Which company would you stay with?");
  d.part("The signature");
  await d.diagram(sheets["evidence"], "The loop of this program ends with Records. Now you see why. For most of the 24 lines there is already a proof in an earlier module.");
  await d.quote("“Yes” is a feeling. “Restored on 15 October, in 41 minutes” is a proof.", "Lesson 13.9", "Let each student say one 'yes' about their own project and turn it into a proof with a date.");
  await d.closing("What to remember", [["PencilLine", "Look where trust changes"], ["UserCheck", "Ask at each request: is this yours?"], ["Key", "Small rights turn a disaster into an incident"], ["Fingerprint", "Names move, fingerprints do not"], ["Camera", "Switch off, do not delete"], ["ClipboardText", "Claim, proof, date"]], "Lab 13.1: The red pen", "Homework: the red pen. And check today if your own root user has a second factor.");
};
module.exports = { sheets, scenes, deck, book: { mark: "M13", title: "Enterprise Sign-Off", sub: "Security hardening and incident response" } };
