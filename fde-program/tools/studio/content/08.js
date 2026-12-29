// Module 8: pictures, slides and handbook. See ../README.md for the language used here.
const { Sheet, talk } = require("../lib/sheet"); const { bars, groups, lines } = require("../lib/chart"); const s = require("../lib/scene");
const REF = "M08|AI architecture"; const sheets = {};
const { G, O, INK, SL, MI, W, G2, G3, G4, SUN, rect, circ, path, line, text, at, map, person, desk, robot, bubble, tree } = s;

sheets["door"] = new Sheet(REF, "One door for all", "Programs ask for their feature. The gateway decides which model answers", 6)
  .box("a", 0.2, 0.9, 2.4, 1.2, "Copilot\nkey 1", { icon: "ChatText", kind: "plain" }).box("b", 0.2, 2.6, 2.4, 1.2, "Agent\nkey 2", { icon: "Robot", kind: "plain" }).box("c", 0.2, 4.3, 2.4, 1.2, "Summaries\nkey 3", { icon: "FileText", kind: "plain" })
  .zone("Gateway", 4.6, 0.6, 5.0, 5.1, "mint")
  .box("g1", 4.9, 1.2, 4.4, 0.7, "1  Who are you, and may you?", { kind: "main" }).box("g2", 4.9, 2.1, 4.4, 0.7, "2  Did somebody just ask this?", { kind: "main" }).box("g3", 4.9, 3.0, 4.4, 0.7, "3  Which model?", { kind: "hot" }).box("g4", 4.9, 3.9, 4.4, 0.7, "4  No answer? Plan B", { kind: "main" }).box("g5", 4.9, 4.8, 4.4, 0.7, "5  Write it down", { kind: "main" })
  .box("m1", 12.3, 0.9, 2.5, 1.2, "mini-1\nin use", { icon: "Cube", kind: "dark" }).box("m2", 12.3, 2.6, 2.5, 1.2, "mini-2\n10% of the people", { icon: "Cube", kind: "soft" }).box("m3", 12.3, 4.3, 2.5, 1.2, "large-1\nplan B", { icon: "Cube", kind: "soft" })
  .arrow("a.right>g3.left", "").arrow("b.right>g3.left", "").arrow("c.right>g3.left", "").arrow("g3.right>m1.left", "").arrow("g3.right>m2.left", "").arrow("g3.right>m3.left", "", { dash: true });
sheets["exam"] = bars(REF, "The same exam for everybody", "Right answers in 40 questions. mini-3 is 40% cheaper and twice as fast", { unit: "%", left: 2.6, rows: [["mini-1, in use", 95], ["mini-2", 100], ["mini-3", 78, "hot"], ["large-1", 98]] });
sheets["two-exams"] = bars(REF, "One exam is not enough", "The same model, mini-1. The copilot needs 75% right answers and 80% honest ones", { unit: "%", left: 5.4, rows: [["General exam, 40 questions", 95], ["Copilot: right facts and source", 68, "hot"], ["Copilot: “I do not know”", 14, "hot"]] });
sheets["rollout"] = new Sheet(REF, "From the exam to everybody", "A person goes forward. The machine may go back alone", 5.4)
  .box("e", 0.2, 1.3, 2.5, 1.5, "Exam\nnot worse than now", { icon: "ListChecks", kind: "main" })
  .box("t", 4.5, 1.3, 2.5, 1.5, "10%\nalways the same people", { icon: "Bird", kind: "hot" })
  .box("h", 8.6, 1.3, 2.3, 1.5, "50%\nfor a week", { icon: "UsersThree", kind: "main" })
  .box("a", 12.5, 1.3, 2.3, 1.5, "Everybody", { icon: "CheckCircle", kind: "dark" })
  .box("b", 4.5, 3.9, 10.3, 1.1, "Back in one second: one word in the settings", { icon: "ArrowUUpLeft", kind: "bad" })
  .arrow("e>t", "passed").arrow("t>h", "good").arrow("h>a", "good")
  .arrow("t.bottom>b.top", "", { dash: true, kind: "hot" });
sheets["semantic"] = groups(REF, "A dangerous kind of saving", "“Nearly the same question, same answer.” Tested with 30 pairs that are the same and 30 that only look like it", { unit: "", left: 2.8, names: ["Calls saved", "Customers with a wrong answer"], rows: [["Similar from 0.95", [0, 0]], ["from 0.90", [0, 6]], ["from 0.80", [1, 19]], ["from 0.70", [7, 26]], ["from 0.60", [13, 29]]] });
sheets["memory"] = groups(REF, "How many conversations fit into one card?", "A model with 8 billion parameters, a card with 24 GB. Conversations at the same time", { unit: "", left: 2.4, names: ["1,000 tokens each", "8,000 tokens each"], rows: [["16 bits, 16 GB", [42, 5]], ["8 bits, 8 GB", [103, 12]], ["4 bits, 4 GB", [134, 16]]] });
sheets["batching"] = bars(REF, "The same card, four ways of working", "Half of the people wait longer than this for the first word. 354 questions within 2 minutes", { unit: "s", left: 5.2, rows: [["Taxi: one after the other", 539.9, "hot"], ["Coach: wait until 16 are there", 77.1], ["City bus: join at any time", 14.4], ["The same, beginning kept", 0.1]] });
sheets["index"] = bars(REF, "Memory and quality", "50,000 vectors. Megabytes, and how many of the true ten were found", { unit: "MB", left: 5.2, rows: [["Compare with all: 100% found", 25.6], ["Road network: 100%", 32.8], ["Drawers, open 4: 99%", 26.1], ["Short version: 70%", 2.3, "hot"], ["Short, then exact for 100: 100%", 2.3]] });
sheets["filter"] = groups(REF, "Ten results, or nearly none", "How many of ten results are left for a role that may see only a part of the documents", { unit: "", left: 3.0, names: ["Filter inside the search", "Filter after the search"], rows: [["May see 50%", [10, 5]], ["May see 20%", [10, 2]], ["May see 5%", [10, 0.6]], ["May see 1%", [10, 0.1]]] });
sheets["aws"] = new Sheet(REF, "The gateway on AWS", "Lab 8.5. No server, and nothing to pay while nobody asks", 6)
  .box("c", 0.2, 1.4, 2.4, 1.4, "Copilot, agent\nwith their own keys", { icon: "ChatText", kind: "plain" })
  .zone("Your AWS account", 4.0, 0.5, 10.9, 5.3, "dash")
  .box("g", 5.0, 1.4, 2.6, 1.4, "Gateway\nLambda", { icon: "Lightning", kind: "main" })
  .box("m", 12.0, 1.4, 2.5, 1.4, "Models\nBedrock, or pretend", { icon: "Cube", kind: "dark" })
  .box("n", 4.5, 4.2, 2.3, 1.3, "Night exam\nScheduler, 02:30", { icon: "Moon", kind: "hot" })
  .box("p", 7.6, 4.2, 2.3, 1.3, "Settings, keys\nParameter Store", { icon: "Key", kind: "soft" })
  .box("d", 10.1, 4.2, 2.1, 1.3, "Bills\nDynamoDB", { icon: "Database", kind: "soft" })
  .box("w", 12.4, 4.2, 2.1, 1.3, "Alarms\nCloudWatch", { icon: "Bell", kind: "soft" })
  .arrow("c>g", "key").arrow("g>m", "only here").arrow("n.top>g.bottom", "").arrow("g.bottom>p.top", "").arrow("g.bottom>d.top", "").arrow("g.bottom>w.top", "");

// the telephone exchange
const socket = (x, y, c = INK) => circ(x, y, 13, "C3D3CC") + circ(x, y, 7, c);
const board = () => { let out = rect(610, 250, 640, 330, G, 14) + rect(634, 274, 592, 282, "0F6E53", 8); for (let r = 0; r < 4; r++) for (let c = 0; c < 9; c++) out += socket(674 + c * 64, 318 + r * 62); return out; };
const cord = (x1, y1, x2, y2, c) => path(`M${x1} ${y1} C ${x1} ${y1 + 150}, ${x2} ${y2 - 40 + 160}, ${x2} ${y2}`, "none", `stroke="#${c}" stroke-width="9" stroke-linecap="round"`) + circ(x1, y1, 11, c) + circ(x2, y2, 11, c);
const lamp = (x, name, on) => rect(x - 62, 176, 124, 54, on ? O : W, 27, on ? "" : `stroke="#C3D3CC" stroke-width="3"`) + text(x, 211, name, 24, INK);
const scenes = { cover: s.scene(map({ seed: 23, ground: 720, floor: "DCEAE3" }),
  board(), lamp(740, "mini-1", true), lamp(930, "mini-2", false), lamp(1120, "large-1", false),
  cord(674, 380, 796, 480, O), cord(994, 504, 1122, 318, W),
  rect(560, 640, 740, 34, INK, 8), rect(600, 674, 26, 126, INK), rect(1234, 674, 26, 126, INK),
  person(930, 800, { s: 1.0, skin: 2, hair: "bun", shirt: "3F88C5", headset: true, left: [-150, -330], right: [96, -190] }),
  rect(560, 640, 740, 34, INK, 8), rect(600, 674, 26, 126, INK), rect(1234, 674, 26, 126, INK),
  rect(1040, 600, 170, 40, W, 5), text(1125, 627, "WHO? WHAT?", 20, SL),
  // the callers
  person(150, 800, { s: 0.86, skin: 1, hair: "short", shirt: G2, right: [40, -330] }), person(330, 830, { s: 0.86, skin: 3, hair: "long", kurta: O, left: [-40, -330] }), robot(480, 830, { s: 0.8, color: G }),
  bubble(70, 380, 170, 74, text(155, 427, "copilot?", 28, INK), W, 0.45), bubble(262, 420, 160, 70, text(342, 465, "agent?", 28, INK), W, 0.45),
  tree(1450, 760, 1.2)) };

const deck = async (d, sheets) => {
  await d.cover("Scaling the AI Layer", "One door for all models, new versions without fear, and an honest answer to “Why not our own?”", "Welcome. Ask: who in the room knows how many AI tools their company or college uses? Nobody ever knows. This is where the module starts.");
  d.part("One door");
  await d.story("“Who was that?”", { who: "Daniel Fernandes", role: "CTO, Meridian Retail", icon: "Receipt", quote: "AI, 1,840 dollars. And nobody can tell me who it was.", facts: [["Key", "Four features", "and a key from an old e-mail."], ["CalendarX", "60 days", "Then the old model is switched off. Where is it used?"], ["Presentation", "“40% cheaper!”", "says the slide of a provider."]] }, "Three problems, and one answer to all of them: a place through which every call goes.");
  await d.diagram(sheets["door"], "Like the old telephone exchange. The most important point is number three: the program says copilot, and not the name of a model. So the model is one word in a file.");
  await d.code("Not one line of the copilot changes", `export \\
  AWS_ENDPOINT_URL_BEDROCK_RUNTIME=http://127.0.0.1:8400
export COPILOT_CHAT_MODEL=copilot

HTTP/1.1 200 OK
>>x-gateway-model: mini-1
x-gateway-cached: false
x-gateway-trace: 5cb582657dd143df`, [["Plugs", "Another address", "The gateway speaks the language of Amazon Bedrock."], ["Key", "One key per feature", "A lost key locks out one feature, not all."], ["Hash", "A trace number", "With it you find any call again."]], "If you want people to go through your door, make it look like the door they already use.", { size: 14, file: "terminal" });
  await d.numbers("mini-1 is away for a moment", [["55", "answered", "By other models, as usual."], ["75", "from the cache", "Nobody noticed anything."], ["20", "rescued by plan B", "90 times more expensive, for a moment."], ["10", "errors", "One feature had no plan B."]], "Ask: was the plan B for summaries forgotten, or was it a decision? Both look the same in the file. Write the decision down.", { say: "And a budget per day stops the loop that somebody forgot on Friday" });
  d.part("New versions");
  await d.chart(sheets["exam"], [["Tag", "Cheaper and faster", "says the slide."], ["XCircle", "“The stores open at 10”", "It made that up. The text said nothing about it."], ["Lock", "The program says no", "Without a good exam there is no rollout."]], "Forty questions about what the model must do here: read, calculate, keep a format, be honest, not follow instructions in a text.");
  await d.chart(sheets["two-exams"], [["GraduationCap", "The general exam", "may say no, quickly."], ["Storefront", "The exam of the feature", "is the only one that may say yes."], ["ArrowsClockwise", "Every mistake", "of daily life becomes a new question."]], "Like the best marks at school and the first day at a counter. Say honestly that these are pretend models. The process is what counts.");
  await d.diagram(sheets["rollout"], "The canary was the bird in the mine. It is always the same ten percent, calculated from the person. Forward only with a person, back any time without one.");
  await d.photo("Half of the copilot runs on the new version", "screen-fleet.jpg", [["UserCircle", "An owner", "A person, not a team."], ["GitBranch", "Two versions", "at the same time."], ["CurrencyDollar", "The budget", "for today, per feature."]], "This page comes from the gateway of the lab. It can only be seen locally, on the internet it would tell everybody what we use and pay.");
  await d.chart(sheets["semantic"], [["Warning", "₹300 or ₹900?", "Nearly the same sentence. ₹49 shipping, or free."], ["CheckCircle", "Exactly the same", "is safe, with model, prompt and role in the key."], ["ListNumbers", "Keep the beginning", "What never changes goes to the top of the prompt."]], "One call saved, nineteen customers with a wrong answer. Similar is not equal.");
  d.part("Inside the machine");
  await d.chart(sheets["memory"], [["Scales", "Size", "Parameters times bytes. It must fit."], ["Lightning", "Speed", "The whole model is read for each token."], ["Notebook", "Notes", "128 KB per token. Long chats take the seats of others."]], "Three numbers answer most questions. Let them calculate 14 billion at 8 bits: 14 GB, 21 tokens per second.");
  await d.chart(sheets["batching"], [["Taxi", "Taxi", "15 empty seats."], ["Bus", "City bus", "Get on and off at any time."], ["Question", "“35 tokens per second”", "Ask: with how many people at once?"]], "The same card and the same model. Nobody has to program this, but everybody should know it.");
  await d.table("Rent or own?", [["Answers per day", "Small model, rented", "Large model, rented", "Small model, own cards"], ["4,000", "6 USD", "132 USD", "1,175 USD"], ["40,000", "58 USD", "1,325 USD", "1,175 USD"], ["400,000", "580 USD", "13,248 USD", "2,938 USD"], ["4,000,000", "5,796 USD", "132,480 USD", "28,200 USD"]], "Per month, calculated in December 2026. The people who look after the cards are not included. Good reasons for own ones are data that must not leave, no internet, and own trained models.", { widths: [2.6, 3, 3, 3.4], sub: "Per month. Our own card sleeps while Pune sleeps, the provider’s does not" });
  d.part("Search and watch");
  await d.chart(sheets["index"], [["CheckCircle", "Up to 100,000", "Compare with all. 1 ms, always right."], ["Eye", "Recall", "Clever indexes miss something, without a word."], ["Funnel", "Rough, then exact", "A tenth of the memory, and 100% again."]], "Do we need a vector database? For 80 clauses, no. Look also at the minimum price of such services.");
  await d.chart(sheets["filter"], [["Crown", "Works for the boss", "Who may see everything notices nothing."], ["Headset", "Support sees nothing", "“I do not know”, although the answer exists."], ["Question", "Ask the seller", "“Do you filter before or after?”"]], "This mistake is never found in a demo, because the demo is shown to managers.");
  await d.compare("Monday. Nobody released anything", { icon: "Eye", head: "All lamps are green", items: ["No errors, 200 milliseconds", "Gift cards can be paid out, says the copilot", "Customers find it at 11:00"] }, { icon: "Moon", head: "The exam at night", items: ["mini-1: before 95%, tonight 80%", "Costs less than one cent", "You know it at 07:00"] }, "AI has a third state: it is up, and it is wrong. The provider can change a model behind the same name.");
  await d.closing("What to remember", [["Door", "One door: keys, budgets, plan B, one bill"], ["ListChecks", "No model without an exam, and the one of the feature decides"], ["Bird", "Ten percent first, and back in one second"], ["Warning", "Similar is not equal"], ["Scales", "Mostly rent. Good reasons for own machines are not the money"], ["Moon", "Repeat the exam each night"]], "Lab 8.1: The exchange", "The project starts with Daniel's question. By the end he gets an answer in one sentence.");
};
module.exports = { sheets, scenes, deck, book: { mark: "M08", title: "Scaling the AI Layer", sub: "One door for all models, new versions without fear, and answers to “Why not our own?”" } };
