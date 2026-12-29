// Module 14: pictures, slides and handbook. See ../README.md for the language used here.
const { Sheet } = require("../lib/sheet"); const { bars } = require("../lib/chart"); const s = require("../lib/scene");
const REF = "M14|Capstone"; const sheets = {};
const { G, O, INK, SL, MI, W, G2, G3, G4, SUN, BOX, rect, circ, path, line, text, map, person, tree, cloud, flag, screen, at, paper } = s;

sheets["clients"] = new Sheet(REF, "Three doors", "What the mail says, and what you should wonder about", 5.6)
  .box("a", 0.2, 0.5, 4.5, 1.5, "Kestrel Logistics\n“We want a chatbot”", { icon: "Truck", kind: "main" }).box("b", 5.2, 0.5, 4.5, 1.5, "Sahyadri Health\n“We want a prediction”", { icon: "Hospital", kind: "main" }).box("c", 10.2, 0.5, 4.5, 1.5, "Bluepeak Insurance\n“We want an agent”", { icon: "Car", kind: "main" })
  .box("d", 0.2, 3.1, 4.5, 1.6, "Why do they call,\nalthough there is a page?", { icon: "Question", kind: "soft" }).box("e", 5.2, 3.1, 4.5, 1.6, "Why do they not come?\nHas somebody asked them?", { icon: "Question", kind: "soft" }).box("f", 10.2, 3.1, 4.5, 1.6, "Nineteen days:\nwho is waiting for whom?", { icon: "Question", kind: "soft" })
  .arrow("a>d", "").arrow("b>e", "").arrow("c>f", "");
sheets["five-days"] = new Sheet(REF, "Five days", "Each day has one sentence that is true in the evening", 5.4)
  .box("a", 0.1, 0.6, 2.6, 1.5, "Monday\npeople, data", { icon: "Ear", kind: "main" }).box("b", 3.15, 0.6, 2.6, 1.5, "Tuesday\none thin line", { icon: "Path", kind: "main" }).box("c", 6.2, 0.6, 2.6, 1.5, "Wednesday\na real user", { icon: "HandPointing", kind: "main" }).box("d", 9.25, 0.6, 2.6, 1.5, "Thursday\nenemies", { icon: "Detective", kind: "hot" }).box("e", 12.3, 0.6, 2.6, 1.5, "Friday\nDemo Day", { icon: "Presentation", kind: "main" })
  .arrow("a>b", "").arrow("b>c", "").arrow("c>d", "").arrow("d>e", "")
  .text(0.1, 2.5, 2.7, "Half a page is with the client, with a number", { size: 20 }).text(3.15, 2.5, 2.7, "One click goes through everything", { size: 20 }).text(6.2, 2.5, 2.7, "You were silent, three things are repaired", { size: 20 }).text(9.25, 2.5, 2.7, "**14:00** the door is closed", { size: 20 }).text(12.3, 2.5, 2.6, "Two rehearsals, then tea", { size: 20 })
  .box("j", 0.1, 4.0, 14.8, 0.9, "Each evening three lines: decided, why, surprised me", { icon: "NotePencil", kind: "soft" });
sheets["ideas"] = new Sheet(REF, "Which idea?", "Annapurna Bakeries asked for a prediction", 5.6)
  .box("a", 0.2, 0.4, 5.0, 1.4, "Predict the bread\nwhat they asked for", { icon: "Sparkle", kind: "plain" }).box("b", 0.2, 3.4, 5.0, 1.4, "Shops type it themselves\nboring", { icon: "DeviceMobile", kind: "main" })
  .box("c", 9.0, 0.4, 5.7, 1.4, "Helps perhaps in half a year\n1 order in 9 is wrong", { icon: "XCircle", kind: "plain" }).box("d", 9.0, 3.4, 5.7, 1.4, "Helps Mr Shinde tonight\nand makes clean data", { icon: "CheckCircle", kind: "hot" })
  .arrow("a>c", "whom, how, sure?").arrow("b>d", "whom, how, sure?").arrow("d>c", "later, with clean data", { dash: true });
sheets["redteam-hour"] = new Sheet(REF, "One hour as an enemy", "Ten minutes the tool, fifty minutes the head", 4.8)
  .box("t", 0.1, 1.0, 2.4, 1.6, "Tool\n10 min", { icon: "Wrench", kind: "main" }).box("h", 3.4, 1.0, 6.4, 1.6, "Five people in your head\n30 min", { icon: "Detective", kind: "hot" }).box("w", 10.7, 1.0, 4.2, 1.6, "Does it help?\n20 min", { icon: "Heart", kind: "main" })
  .arrow("t>h", "").arrow("h>w", "")
  .text(3.4, 2.9, 6.4, "the curious · the greedy · the confused · the talker · the one who left", { size: 20 }).text(0.1, 2.9, 3.0, "finds what is always wrong", { size: 20 }).text(10.7, 2.9, 4.2, "often worth more than a hole", { size: 20 });
sheets["demo-arc"] = bars(REF, "Fifteen minutes", "The demo is the presentation. The technology gets three minutes", { unit: "min", left: 5.0, rows: [["The person and the problem", 2], ["The surprise", 2], ["The thing itself, live", 6, "hot"], ["How, how much, what not", 3], ["What comes next", 2]] });
sheets["endings"] = new Sheet(REF, "Three endings", "Choose one today, together. “We will see” is none of them", 5.4)
  .box("p", 0.2, 1.9, 3.2, 1.4, "The pilot\nFriday, 17:00", { icon: "Flag", kind: "dark" })
  .box("a", 6.2, 0.3, 8.5, 1.2, "It goes on\nowner, money, date", { icon: "Play", kind: "main" }).box("b", 6.2, 2.0, 8.5, 1.2, "It stops\nswitched off, data deleted, written down", { icon: "Stop", kind: "soft" }).box("c", 6.2, 3.7, 8.5, 1.2, "It is parked\nuntil a date with a decision", { icon: "Pause", kind: "hot" })
  .arrow("p.right>a.left", "").arrow("p>b", "").arrow("p.right>c.left", "");
sheets["ladder"] = new Sheet(REF, "The ladder of attention", "Beginners publish only the last step", 5.8)
  .box("a", 0.2, 3.8, 3.3, 1.4, "3 seconds\na sentence", { icon: "TextT", kind: "hot" }).box("b", 4.0, 2.7, 3.3, 1.4, "30 seconds\npicture, 3 numbers", { icon: "Image", kind: "main" }).box("c", 7.8, 1.6, 3.3, 1.4, "3 minutes\nthe case study", { icon: "FileText", kind: "main" }).box("d", 11.6, 0.5, 3.2, 1.4, "30 minutes\nthe code", { icon: "GitBranch", kind: "main" })
  .arrow("a.top>b.left", "").arrow("b.top>c.left", "").arrow("c.top>d.left", "");
sheets["star"] = new Sheet(REF, "A story with four corners", "And a fifth one that many people forget", 5.0)
  .box("s", 0.1, 0.9, 2.5, 1.5, "Situation\n2 sentences", { icon: "MapPin", kind: "soft" }).box("t", 3.2, 0.9, 2.2, 1.5, "Task\n1 sentence", { icon: "Target", kind: "soft" }).box("a", 6.0, 0.9, 4.2, 1.5, "Action\nwhat I did, step by step", { icon: "Hammer", kind: "main" }).box("r", 10.8, 0.9, 4.0, 1.5, "Result\nwith a number", { icon: "TrendUp", kind: "main" })
  .arrow("s>t", "").arrow("t>a", "").arrow("a>r", "").box("n", 6.0, 3.2, 8.8, 1.1, "Since then I do it differently", { icon: "ArrowClockwise", kind: "hot" }).arrow("r.bottom>n.top", "", { from: 0.5, via: [[12.8, 2.8], [10.4, 2.8]] });
sheets["ninety"] = new Sheet(REF, "Ninety days", "Understand, finish something small, go along", 4.8)
  .box("a", 0.2, 0.7, 4.2, 1.6, "Days 1 to 30\nunderstand", { icon: "MagnifyingGlass", kind: "main" }).box("b", 5.4, 0.7, 4.2, 1.6, "Days 31 to 60\nsomething small, done", { icon: "CheckCircle", kind: "main" }).box("c", 10.6, 0.7, 4.2, 1.6, "Days 61 to 90\ngo along to clients", { icon: "Handshake", kind: "hot" }).arrow("a>b", "").arrow("b>c", "")
  .text(0.2, 2.7, 4.3, "Ten talks. Five old incident reports. Repair the instructions", { size: 20 }).text(5.4, 2.7, 4.3, "The Monday report that somebody makes by hand", { size: 20 }).text(10.6, 2.7, 4.2, "Notes first, then a small part. Ask what to do more, and what less", { size: 20 });

const scenes = { cover: s.scene(rect(0, 0, 1600, 900, "CFE9F2"), circ(1230, 170, 74, SUN), cloud(300, 170, 1.1), cloud(1010, 110, 0.7), cloud(1440, 330, 0.9),
  path("M0 620 L240 380 L420 540 L640 330 L860 560 L1100 360 L1330 560 L1600 400 L1600 900 L0 900 Z", "9CC9C0"), path("M240 380 L300 434 L250 446 L196 424 Z M640 330 L706 394 L640 410 L586 380 Z M1100 360 L1166 416 L1096 428 L1050 402 Z", W),
  path("M0 900 L0 780 L330 600 Q560 470 800 452 Q1040 470 1270 600 L1600 780 L1600 900 Z", G2), path("M0 900 L0 850 L420 660 Q640 560 820 556 Q1010 566 1220 670 L1600 850 L1600 900 Z", G),
  // the path that comes up, with fourteen stones
  path("M700 900 Q560 830 700 770 T760 660 T800 560", "none", 'stroke="#F6E3B4" stroke-width="30" stroke-linecap="round"'),
  // the stage on the summit
  rect(560, 536, 520, 26, "8A6F4D", 6), rect(580, 562, 480, 40, "6E563A"),
  flag(596, 536, 340, O), screen(850, 300, 210, 140, "chart"), rect(946, 440, 18, 96, SL),
  person(775, 536, { s: 0.92, skin: 3, hair: "curly", shirt: O, pants: INK, right: [80, -216], left: [-66, -150] }),
  // the friends below
  ...[[470, 850, 1, "short", "3F88C5", 24], [590, 870, 3, "bun", G4, 0], [930, 868, 2, "long", SUN, 0], [1060, 850, 4, "short", W, 0], [1170, 830, 0, "bald", "F0A37A", 0]].map(([x, y, skin, hair, shirt], i) => person(x, y, { s: 0.74, skin, hair, shirt, left: i % 2 ? [-70, -250] : [-54, -130], right: i % 2 ? [70, -250] : [64, -240] })),
  tree(180, 800, 1.1), tree(1430, 800, 1.2), tree(300, 760, 0.8), tree(1330, 760, 0.8)) };

const deck = async (d, sheets) => {
  await d.cover("Capstone and Hiring Readiness", "A new client, a full simulation, and the way into the job", "Welcome to the last module. Nobody holds the ladder any more. The only question: does it transfer?");
  d.part("Five days");
  await d.story("Monday, nine o’clock", { who: "Rohit Deshpande", role: "Chief Operating Officer, Kestrel", icon: "Truck", quote: "We want an AI chatbot. The budget is approved. You have five days.", facts: [["Question", "A solution", "stands in the mail. The problem does not."], ["Recycle", "Use everything", "that you have built in thirteen modules."], ["Users", "Not alone", "Your classmate is your red team."]] }, "Read the mail aloud. Ask: what is wrong with it? Nothing. But it contains a solution, not a problem.");
  await d.diagram(sheets["clients"], "Let the class choose. Do not reveal anything. If somebody has run 'teach', they take another client.");
  await d.diagram(sheets["five-days"], "Dev opens the editor on Monday, Tara on Tuesday after lunch. Who is drinking tea on Friday? Stress the closed door on Thursday at 14:00.");
  await d.code("Half a page on Monday", `I understood this: ...

>>The number that should change: from ... to ...

This is not part of it: ...

I need from you: ... by ...

Please tell me by tomorrow at ten if I am wrong.`, [["Hash", "No number", "Then you do not know yet what you are building."], ["Prohibit", "Not part of it", "Saves you on Thursday."], ["ChatText", "“If I am wrong”", "People like to correct. Use it."]], "Let everybody write this half page for a project of their own in five minutes. The number is always the hard part.", { size: 16, file: "to the client" });
  await d.diagram(sheets["ideas"], "The boring idea wins: it helps somebody by name tonight, and it creates the data for the clever idea later. This is how you say yes to the goal and bring another way.");
  await d.compare("Real or paper?", { icon: "MaskSad", head: "Fraud", items: ["Numbers that nobody measured", "“It is all live”", "Found out by the first question", "Nobody believes the rest"] }, { icon: "Scissors", head: "An honest demo", items: ["The uncertain part is real", "The rest is made of paper", "“Real today, not yet”", "On the slide, in one line"] }, "Leaving things out is allowed. Hiding it is not.");
  d.part("Friendly enemies");
  await d.diagram(sheets["redteam-hour"], "First the written permission. The tool finds what is always wrong. It did not find that Asha can read Ravi's invoice. Why not? It does not know what belongs to whom.");
  await d.compare("How to say it", { icon: "Megaphone", head: "Not like this", items: ["“Your security is a joke”", "“The page is broken”", "“You should use OAuth”"] }, { icon: "Handshake", head: "Like this", items: ["“As patient 16 I could open 17”", "“Double click makes two orders”", "“Yesterday’s ticket still works”"] }, "And the other side: only 'Thank you. Show me.' Practise it in pairs: one finds, one listens without defending.");
  d.part("Demo Day");
  await d.chart(sheets["demo-arc"], [["User", "Begin with a person", "Not with you, not with React."], ["CloudRain", "Show the rain", "Let something go wrong on purpose."], ["ArrowRight", "End with a question", "A decision, a date, a name."]], "Six of fifteen minutes belong to the live demo. Let two students tell their project in 60 seconds without a single technology.");
  await d.steps("When it fails on the stage", [["Laptop", "Plan B", "Runs on your own computer."], ["VideoCamera", "Plan C", "The recording, three minutes."], ["Images", "Plan D", "Five pictures in the slides."], ["SmileyWink", "And you", "One sentence, then go on."]], "Never repair in front of people. Four minutes of typing in silence are worse than any error.", { sub: "Prepared on Thursday, hopefully never used" });
  await d.diagram(sheets["endings"], "'We will see' is not an ending. Ask: shall I switch it off on Friday the 29th if I hear nothing? People suddenly decide.");
  d.part("The way into the job");
  await d.diagram(sheets["ladder"], "The first reader has perhaps thirty seconds. Show a repository of a student, with permission, for thirty seconds. Then ask: what was it, for whom?");
  await d.compare("One line in the CV", { icon: "Stack", head: "A wall of names", items: ["“Developed a RAG chatbot”", "“using LangChain, FastAPI”", "“and AWS Bedrock”", "Fits 300 other people"] }, { icon: "Target", head: "What for whom", items: ["“Assistant for a support team”", "“under 3 minutes, not 15”", "“each answer with its source”", "“practice project, 60 questions”"] }, "The numbers here are an example. Only numbers that you have measured. And always say when it is a practice project.");
  await d.diagram(sheets["star"], "Six stories are enough. They have to be your own: a borrowed story breaks at the second question. Practise in pairs, the partner asks the second question.");
  await d.steps("A case in six steps", [["Ear", "Repeat", "Say it in your words."], ["Question", "Ask", "Who, how often, today?"], ["ChatText", "Assume", "Aloud."], ["Scissors", "Choose", "The smallest thing."], ["Warning", "Risks", "Data, people, rights."], ["ChartLineUp", "Notice", "After two weeks."]], "'A chain of cinemas wants AI. What do you do?' Play it with one volunteer for five minutes. The first two minutes belong to questions.", { sub: "“A chain of cinemas wants AI. What do you do?”" });
  await d.diagram(sheets["ninety"], "The first day feels like a mistake for everybody. A stupid question costs nothing in the first month.");
  await d.quote("Now go and find out what somebody really needs.", "Lesson 14.9", "Be silent for a moment. Then thank the group. Ask everybody for one thing that they will do in the next seven days.");
  await d.closing("What to remember", [["Question", "The mail contains a solution. Find the problem"], ["Path", "One thin line on Tuesday"], ["Prohibit", "Thursday, 14:00: closed"], ["Ear", "“Thank you. Show me”"], ["CloudRain", "Show the rain, too"], ["Hash", "True, with a number, and yours"]], "Lab 14.1: A room full of strangers", "The program ends here. Point to the interview book and to the FDE Lab for further practice.");
};
module.exports = { sheets, scenes, deck, book: { mark: "M14", title: "Capstone and Hiring Readiness", sub: "A new client, a full simulation, and the way into the job" } };
