// Module 10: pictures, slides and handbook. See ../README.md for the language used here.
const { Sheet, talk } = require("../lib/sheet"); const { bars, groups, lines } = require("../lib/chart"); const s = require("../lib/scene");
const REF = "M10|Docker and Kubernetes"; const sheets = {};
const { G, O, INK, SL, MI, W, G2, G3, G4, SUN, BOX, GREY, rect, circ, path, line, text, map, person, cloud } = s;

sheets["layers"] = new Sheet(REF, "The layers of our backend", "Read from the bottom. After a change, everything above it is built again", 6)
  .box("e", 0.3, 0.3, 8.2, 0.9, "How to start it\nchanges: hardly ever, and it costs nothing", { icon: "Play", kind: "plain" })
  .box("d", 0.3, 1.4, 8.2, 0.9, "Our code, 168 KB\nchanges: ten times a day", { icon: "Code", kind: "hot" })
  .box("c", 0.3, 2.5, 8.2, 0.9, "The packages, 140 MB\nchange: once a month", { icon: "Package", kind: "main" })
  .box("b", 0.3, 3.6, 8.2, 0.9, "Python 3.13, 40 MB\nchanges: every few weeks", { icon: "Terminal", kind: "main" })
  .box("a", 0.3, 4.7, 8.2, 0.9, "A small Linux, 88 MB\nchanges: every few weeks", { icon: "HardDrives", kind: "dark" })
  .box("x", 9.6, 0.9, 5.1, 1.5, "Code on top\na corrected comma: two seconds", { icon: "Lightning", kind: "soft" })
  .box("y", 9.6, 3.2, 5.1, 1.5, "Code below the packages\na corrected comma: 140 MB again", { icon: "Hourglass", kind: "bad" })
  .arrow("d.right>x.left", "").arrow("c.right>y.left", "", { kind: "hot", dash: true });
sheets["compose"] = new Sheet(REF, "The whole of Meridian", "One command, 18 seconds. One door, and the database in a room of its own", 6.2)
  .box("u", 0.2, 2.4, 2.1, 1.2, "Browser\n:8080", { icon: "Browser", kind: "plain" })
  .zone("front", 3.0, 0.2, 8.2, 5.8, "mint").zone("data: no way to the internet", 11.6, 0.2, 3.2, 5.8, "soft")
  .box("e", 3.3, 2.4, 2.0, 1.2, "edge\nthe only door", { icon: "Door", kind: "hot" })
  .box("d", 6.2, 0.8, 2.2, 0.95, "dashboard", { icon: "ChartBar", kind: "main" }).box("a", 6.2, 2.5, 2.2, 1.0, "api", { icon: "Gear", kind: "main" }).box("c", 6.2, 3.85, 2.2, 0.85, "copilot", { icon: "ChatText", kind: "main" }).box("g", 6.2, 4.95, 2.2, 0.85, "agent", { icon: "Robot", kind: "main" })
  .box("p", 9.0, 4.95, 2.0, 0.85, "partners", { icon: "Truck", kind: "plain" }).box("w", 9.0, 3.85, 2.0, 0.85, "gateway", { icon: "ArrowsMerge", kind: "plain" })
  .box("db", 11.95, 2.4, 2.5, 1.2, "db\nPostgreSQL", { icon: "Database", kind: "dark" }).box("r", 11.95, 4.4, 2.5, 1.2, "prepare\nruns once", { icon: "Wrench", kind: "plain" })
  .arrow("u>e", "").arrow("e.right>d.left", "").arrow("e.right>a.left", "").arrow("e.right>c.left", "").arrow("e.right>g.left", "").arrow("a>db", "").arrow("r.top>db.bottom", "").arrow("g>p", "");
sheets["loop"] = new Sheet(REF, "Wish and reality", "Kubernetes compares them all day and all night. Like the thermostat on your wall", 4.8)
  .box("w", 0.4, 1.4, 3.8, 1.7, "Your wish\n2 copies of api\nversion 3fd25fb", { icon: "NotePencil", kind: "main" })
  .box("c", 5.6, 1.4, 3.8, 1.7, "Compare\nDifferent? Then act", { icon: "Scales", kind: "hot" })
  .box("r", 10.8, 1.4, 3.8, 1.7, "Reality\n1 copy is running", { icon: "Eye", kind: "soft" })
  .arrow("w>c", "").arrow("r>c", "").arrow("c.bottom>r.bottom", "start one more", { via: [[7.5, 4.0], [12.7, 4.0]] });
sheets["cluster"] = new Sheet(REF, "How a request finds its way", "Pods come and go. The Service has a fixed name and finds them by their label", 6)
  .box("u", 0.2, 2.2, 2.2, 1.3, "Browser\n/api/orders", { icon: "Browser", kind: "plain" })
  .zone("Namespace: meridian", 3.1, 0.2, 11.7, 5.5, "mint")
  .box("i", 3.5, 2.2, 2.4, 1.3, "Ingress\nsorts by address", { icon: "Door", kind: "hot" })
  .box("s1", 7.0, 0.9, 2.6, 1.0, "Service\ndashboard", { icon: "Signpost", kind: "plain" }).box("s2", 7.0, 2.35, 2.6, 1.0, "Service\napi", { icon: "Signpost", kind: "main" }).box("s3", 7.0, 3.9, 2.6, 1.0, "Service\ncopilot", { icon: "Signpost", kind: "plain" })
  .box("p1", 11.0, 1.7, 3.3, 0.95, "Pod  9bwp8\napp: api", { icon: "Cube", kind: "main" }).box("p2", 11.0, 3.05, 3.3, 0.95, "Pod  rslmr\napp: api", { icon: "Cube", kind: "main" }).box("p3", 11.0, 4.4, 3.3, 0.95, "Pod  k2x4d\nnot ready yet", { icon: "Cube", kind: "ghost" })
  .arrow("u>i", "").arrow("i.right>s1.left", "").arrow("i.right>s2.left", "").arrow("i.right>s3.left", "").arrow("s2.right>p1.left", "").arrow("s2.right>p2.left", "");
sheets["probes"] = new Sheet(REF, "Three questions, three consequences", "The most expensive mistake is to ask the same question twice", 5)
  .box("a", 0.3, 0.4, 4.5, 1.9, "startup\n“Have you finished starting?”", { icon: "SunHorizon", kind: "soft" }).box("b", 5.25, 0.4, 4.5, 1.9, "readiness\n“Can you serve somebody now?”\nmay ask the database", { icon: "Handshake", kind: "main" }).box("c", 10.2, 0.4, 4.5, 1.9, "liveness\n“Are you still alive?”\nmust not ask the database", { icon: "Heartbeat", kind: "hot" })
  .box("x", 0.3, 3.1, 4.5, 1.2, "Wait\nthe others are not asked yet", { icon: "Hourglass", kind: "plain" }).box("y", 5.25, 3.1, 4.5, 1.2, "Send no visitors\nand leave it alone", { icon: "Signpost", kind: "plain" }).box("z", 10.2, 3.1, 4.5, 1.2, "Restart it", { icon: "ArrowsClockwise", kind: "bad" })
  .arrow("a>x", "no", {}).arrow("b>y", "no", {}).arrow("c>z", "no", { kind: "hot" });
sheets["release"] = bars(REF, "Errors during a release", "Eight customers click while all copies are replaced", { unit: "", left: 5.6, rows: [["No probe, no waiting", 72], ["With a readiness probe", 67], ["And 5 seconds of patience", 0, "hot"]] });
sheets["resources"] = new Sheet(REF, "Requests and limits", "The backend: 76 MB used, 160 reserved, 320 is the wall", 5.4)
  .box("a", 0.4, 1.0, 3.2, 1.6, "76 MB\nused today", { icon: "User", kind: "main" })
  .box("b", 3.7, 1.0, 3.4, 1.6, "requests: 160 MB\nthe reserved table", { icon: "ForkKnife", kind: "soft" })
  .box("c", 7.2, 1.0, 4.4, 1.6, "free to use\nif the server has room", { icon: "ArrowsOut", kind: "ghost" })
  .box("d", 11.7, 1.0, 2.9, 1.6, "limits: 320 MB\nthe wall", { icon: "Wall", kind: "hot" })
  .box("x", 0.4, 3.4, 6.7, 1.4, "Too much memory: killed\nOOMKilled, exit code 137", { icon: "Skull", kind: "bad" }).box("y", 7.9, 3.4, 6.7, 1.4, "Too much processor: only slower\nso we set no wall there", { icon: "Speedometer", kind: "soft" });
sheets["talk"] = new Sheet(REF, "Who can talk to whom", "First nobody. Then each connection is one line with a reason", 6.2)
  .box("f", 0.2, 2.4, 2.3, 1.2, "Front door", { icon: "Door", kind: "hot" })
  .box("d", 4.0, 0.3, 2.5, 1.0, "dashboard", { icon: "ChartBar", kind: "main" }).box("a", 4.0, 1.85, 2.5, 1.0, "api", { icon: "Gear", kind: "main" }).box("c", 4.0, 3.4, 2.5, 1.0, "copilot", { icon: "ChatText", kind: "main" }).box("g", 4.0, 4.95, 2.5, 1.0, "agent", { icon: "Robot", kind: "main" })
  .box("db", 9.0, 1.85, 2.5, 1.0, "db", { icon: "Database", kind: "dark" }).box("w", 9.0, 3.4, 2.5, 1.0, "gateway", { icon: "ArrowsMerge", kind: "soft" }).box("p", 9.0, 4.95, 2.5, 1.0, "partners", { icon: "Truck", kind: "soft" })
  .box("n", 12.4, 0.3, 2.4, 1.3, "Internet\nnobody", { icon: "Prohibit", kind: "bad" })
  .arrow("f.right>d.left", "").arrow("f.right>a.left", "").arrow("f.right>c.left", "").arrow("f.right>g.left", "").arrow("a>db", "only api", { kind: "main" }).arrow("c>w", "").arrow("g>p", "")
  .text(11.9, 3.1, 2.9, "The agent has no way to the database. It must ask the api, and the api checks every rule.", { size: 17, color: SL });
sheets["gitops"] = new Sheet(REF, "GitOps", "The cluster pulls. Nobody outside has a key to it", 5.4)
  .box("y", 0.2, 1.0, 2.6, 1.4, "You\ncommit, review", { icon: "User", kind: "plain" })
  .box("p", 3.8, 1.0, 2.9, 1.4, "Pipeline\ntests and builds", { icon: "Factory", kind: "soft" })
  .box("r", 3.8, 3.5, 2.9, 1.3, "Registry\nimages", { icon: "Package", kind: "soft" })
  .box("g", 7.7, 1.0, 2.7, 1.4, "Git\nthe truth", { icon: "GitBranch", kind: "main" })
  .zone("Cluster", 11.0, 0.3, 3.8, 4.8, "mint")
  .box("f", 11.4, 1.0, 3.0, 1.4, "Flux\ncompares, repairs", { icon: "ArrowsClockwise", kind: "hot" }).box("k", 11.4, 3.5, 3.0, 1.3, "Pods", { icon: "Cube", kind: "main" })
  .arrow("y>p", "").arrow("p.bottom>r.top", "").arrow("p>g", "").arrow("f>g", "").arrow("f.bottom>k.top", "").arrow("k.left>r.right", "");
sheets["status"] = new Sheet(REF, "What the status tells you", "kubectl get pods, and then the next step", 6.2)
  .box("a", 0.2, 0.3, 7.1, 0.95, "ErrImagePull\nno such image, or no key: describe", { icon: "Image", kind: "soft" }).box("b", 0.2, 1.45, 7.1, 0.95, "CreateContainerConfigError\na setting is missing: describe", { icon: "Gear", kind: "soft" }).box("c", 0.2, 2.6, 7.1, 0.95, "CrashLoopBackOff\nstarts and dies: logs --previous", { icon: "ArrowsClockwise", kind: "main" }).box("d", 0.2, 3.75, 7.1, 0.95, "OOMKilled\ntoo much memory: describe, top", { icon: "Skull", kind: "main" })
  .box("e", 7.7, 0.3, 7.1, 0.95, "Pending\nno server has a place: describe", { icon: "Hourglass", kind: "soft" }).box("f", 7.7, 1.45, 7.1, 0.95, "Running, but 0/1\n“not ready”: which question failed?", { icon: "Question", kind: "main" }).box("g", 7.7, 2.6, 7.1, 2.1, "All green, and still broken\nlook at the road, not at the houses:\nlabels, endpointslices, network rules", { icon: "Warning", kind: "hot" })
  .text(0.2, 5.1, 14.4, "Began with the last release? First go back, then search.", { size: 22, bold: true, color: G });

// the harbour: a ship, a crane, boxes with signs, the helmsman
const box = (x, y, c, w = "") => rect(x, y, 150, 74, c, 4) + [0, 1, 2, 3, 4, 5, 6].map((i) => rect(x + 12 + i * 20, y + 8, 5, 58, "12263A", 1).replace("<rect", '<rect opacity="0.14"')).join("") + (w ? rect(x + 18, y + 22, 114, 30, W, 4) + text(x + 75, y + 44, w, 20, INK) : "");
const scenes = { cover: s.scene(map({ seed: 10, ground: 640, floor: "7FB3C9" }),
  cloud(260, 130, 1.0), cloud(1380, 110, 0.9),
  // crane
  rect(1236, 150, 26, 560, O), rect(1330, 150, 26, 560, O), rect(760, 140, 680, 28, O, 4), line([[1249, 300], [1343, 200]], O, 10), line([[1249, 460], [1343, 360]], O, 10), line([[1249, 620], [1343, 520]], O, 10), rect(1255, 168, 82, 62, INK, 6),
  line([[868, 168], [868, 262]], INK, 5), line([[932, 168], [932, 262]], INK, 5), rect(840, 258, 120, 10, INK), box(825, 268, O, "agent"),
  // ship
  path("M300 640 L1130 640 L1070 770 Q1060 790 1035 790 L420 790 Q395 790 385 772 Z", INK), rect(318, 660, 790, 14, O),
  rect(360, 420, 150, 220, W, 6), rect(376, 440, 118, 48, "3F88C5", 4), rect(350, 404, 170, 20, G, 4), rect(474, 330, 34, 76, G, 4), rect(474, 348, 34, 14, SUN),
  box(560, 566, G, "api"), box(715, 566, G, "api"), box(870, 566, G3, "copilot"), box(560, 487, "3F88C5", "db"), box(715, 487, SUN, "edge"),
  // helmsman on the bridge, and somebody with the list on the pier
  person(412, 494, { s: 0.42, skin: 2, hair: "short", shirt: G2, bust: true }),
  rect(1130, 700, 470, 200, "C9B79A"), rect(1130, 690, 470, 14, "A08A68"),
  person(1175, 884, { s: 0.92, skin: 3, hair: "long", shirt: "3F88C5", helmet: true, vest: true, left: [-66, -205], right: [70, -150] }), s.paper(1068, 640, 70, 88, 4, -6),
  box(1400, 812, G2), box(1420, 734, O),
  line([[60, 800], [200, 800]], W, 6), line([[180, 850], [340, 850]], W, 6), line([[620, 840], [800, 840]], W, 6), line([[880, 866], [1010, 866]], W, 6)) };

const deck = async (d, sheets) => {
  await d.cover("Containerizing Meridian", "Docker and Kubernetes: from “works on my machine” to “works, whatever happens”", "Welcome. Ask who has ever said the sentence: but it works on my machine.");
  d.part("Boxes");
  await d.story("“Then let us send your machine”", { who: "Harish Iyer", role: "Head of Infrastructure", icon: "Desktop", quote: "It works on your machine? Then let us send your machine to the customers.", facts: [["Terminal", "Wrong Python", "Yours is 3.13, his is 3.9."], ["Package", "Missing packages", "Installed by you, last year, by hand."], ["Warning", "And now", "the report of the finance team is broken, too."]] }, "That is a joke, and it is what we do in this module. Tell the story of the steel box of 1956: the crane does not ask what is inside.");
  await d.diagram(sheets["layers"], "What seldom changes stands at the bottom of the picture, that is at the top of the Dockerfile. 168 kilobytes of our code, 140 megabytes of packages.");
  await d.compare("The same program, two boxes", { icon: "Trash", head: "The first try", items: ["More than 1 GB, with .git and .env inside", "Runs as root", "Needs 10 seconds to stop, exit code 137", "Different tomorrow than today"] }, { icon: "Package", head: "After five repairs", items: ["371 MB, only what it needs", "User 10001, cannot write", "Stops in 1 second, exit code 0", "Locked versions, tag = commit"] }, "The size of the first try depends on what lies in the folder. The ten seconds come from the missing brackets around CMD: a shell swallows the signal.");
  await d.diagram(sheets["compose"], "One command, 18 seconds. Ask: which container has ports? Only one. Who can reach the database? Only the api and prepare.");
  await d.numbers("Three copies are not three times one", [["33", "of 90 messages", "arrived with three copies. Each told only its own visitors."], ["10", "of 15 starts", "crashed: all wanted to create the same table."], ["90", "of 90", "after the repair. The news go through the database."]], "Both really happened to us. Ask each program: what do you keep in your memory, and who else would need to know?", { say: "What works with one copy does not automatically work with three" });
  await d.photo("Turn the lights on", "screen-grafana.jpg", [["Gauge", "Prometheus", "asks each copy every five seconds."], ["ChartLine", "Grafana", "draws it. Three copies, 159 requests per second."], ["Question", "Who needs what?", "Orders per minute for Priya, time to answer for Harish."]], "The numbers come from the metrics address of Module 3. Show the gap in the top right: there we had stopped the copies.");
  d.part("The helmsman");
  await d.diagram(sheets["loop"], "The one idea of Kubernetes. Delete a pod in front of the class: three seconds later there is a new one.");
  await d.diagram(sheets["cluster"], "Seven words: node, pod, deployment, service, ingress, config, namespace. Follow one click with your finger.");
  await d.diagram(sheets["probes"], "If liveness asks the database, a hiccup of the database restarts all copies at once, and becomes an outage.");
  await d.chart(sheets["release"], [["Handshake", "Readiness alone", "helps the new copies. The errors come from the old ones."], ["Clock", "Five seconds", "until all doors have heard that somebody is leaving."], ["ArrowUUpLeft", "A bad version", "never gets ready, so nobody notices it."]], "Everybody talks about readiness. We measured it: it brought almost nothing alone. One line, preStop sleep 5, brought zero errors out of 2,872.");
  await d.diagram(sheets["resources"], "Measure with kubectl top, then add some air. Requests is a reservation, and you pay for it.");
  d.part("Rules and truth");
  await d.diagram(sheets["talk"], "Meera asks: the agent reads letters from strangers, can it reach the database? Now you can show it, because the script really knocks at each door.");
  await d.diagram(sheets["gitops"], "Undo is git revert: 11.8 seconds, 3,576 visits, no error. And no key to the cluster lies on any laptop.");
  await d.diagram(sheets["status"], "The table for the night. Three commands: get, describe, logs with --previous.");
  await d.compare("Does the client need Kubernetes?", { icon: "House", head: "Rather not", items: ["One website, 40 requests per second", "One developer", "A release every two weeks", "Nobody who looks after it"] }, { icon: "Boat", head: "Yes", items: ["Many services, several teams", "Releases every day", "Servers may die without a call", "People who know it, or want to"] }, "An FDE is trusted because of the no. EKS costs ten cents per hour before the first container runs.");
  await d.closing("What to remember", [["Package", "What seldom changes comes first. Never “latest”"], ["NotePencil", "You write a wish, Kubernetes compares"], ["Heartbeat", "Liveness never asks the database"], ["Clock", "Five seconds of patience: 0 errors"], ["Prohibit", "First nobody, then each line with a reason"], ["GitBranch", "Git is the truth. Undo is a revert"]], "Lab 10.1: Your first box", "Lab 10.4 is the one that gets people jobs: eight faults, three commands, one stopwatch.");
};
module.exports = { sheets, scenes, deck, book: { mark: "M10", title: "Containerizing Meridian", sub: "Docker and Kubernetes: from “works on my machine” to “works, whatever happens”" } };
