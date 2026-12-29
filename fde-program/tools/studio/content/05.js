const { Sheet, talk } = require("../lib/sheet");
const { bars, groups, lines } = require("../lib/chart");
const s = require("../lib/scene");
const REF = "M05|Production RAG";
const sheets = {};
const { G, O, INK, SL, MI, W, G2, G3, G4, SUN, BOX, BOX2, GREY, rect, circ, path, line, text, at, map, person, shelf, desk, paper, bubble, laptop, scene } = s;

sheets["rag"] = new Sheet(REF, "First search, then write", "An exam with an open book instead of from memory", 5.4)
  .box("kavya", 0, 1.0, 2.9, 1.3, "Support\nasks a question", { icon: "Headset", kind: "soft" })
  .box("search", 5.4, 1.0, 3.2, 1.3, "Search\nfinds 4 clauses", { icon: "MagnifyingGlass", kind: "main" })
  .box("model", 11.4, 1.0, 3.6, 1.3, "Writer\nonly from these clauses", { icon: "PencilLine", kind: "hot" })
  .box("docs", 5.4, 3.7, 3.2, 1.3, "Policies\ncut into 80 clauses", { icon: "Books", kind: "dark" })
  .arrow("kavya>search", "question", { n: 1 }).arrow("docs>search", "the best ones", { n: 2 }).arrow("search>model", "question + clauses", { n: 3 })
  .arrow("model.top>kavya.top", "answer with its source", { n: 4, kind: "hot", via: [[13.2, 0.35], [1.45, 0.35]], leg: 1 });

const dot = (sh, x, y, word, color, right) => sh.icon("Circle", x, y, 0.22, color).text(x + 0.35, y - 0.17, 2.2, word, { size: 20 });
{
  const m = new Sheet(REF, "A map of meanings", "Near means similar. Real maps have hundreds of directions, not two", 5.4)
    .zone("things to wear", 0.3, 0.2, 5.4, 2.4, "mint").zone("things with a plug", 8.6, 0.2, 6.2, 2.4, "soft").zone("changing your mind", 4.4, 3.0, 6.4, 2.3, "white");
  for (const [x, y, w] of [[0.9, 1.1, "shoe"], [1.9, 1.8, "sneaker"], [3.7, 1.3, "shirt"], [9.2, 1.1, "electronics"], [10.6, 1.8, "headphones"], [12.4, 1.2, "power bank"], [5.0, 3.9, "return"], [5.9, 4.6, "send back"], [8.2, 4.1, "refund"]]) dot(m, x, y, w, "0B5D45");
  dot(m, 12.4, 4.2, "pressure cooker", "5B6B7A");
  dot(m, 7.7, 4.8, "my sneakers back", "F26B21");
  sheets["map"] = m;
}

sheets["tune"] = groups(REF, "Too low and it lies, too high and it is silent", "Right and honest answers at different limits, practised questions", { unit: "%", left: 2.4, names: ["right answer", "honest “I do not know”"], rows: [["0.40", [96, 71]], ["0.45", [96, 86]], ["0.50", [96, 100]], ["0.55", [88, 100]], ["0.60", [72, 100]]] });
sheets["overfit"] = groups(REF, "The practice exam and the real one", "Right answers with the right source, 25 questions each", { unit: "%", left: 4, names: ["practised questions", "new questions"], rows: [["First version", [36, 72]], ["After repairs", [96, 76]]] });
sheets["cuts"] = groups(REF, "Where you cut decides", "Hybrid search on the practised questions", { unit: "%", left: 3.6, names: ["right answer", "honest “I do not know”"], rows: [["By clause", [96, 100]], ["By section", [92, 86]], ["Every 40 words", [92, 86]]] });
sheets["words"] = bars(REF, "An afternoon with Sofia", "Right answers, practised questions", { unit: "%", left: 5, rows: [["Without the word list", 76], ["With 61 pairs of words", 96, "hot"]] });

sheets["gates"] = new Sheet(REF, "Four gates for one question", "Three look for trouble, the last one always has an answer", 5.8)
  .box("q", 0, 0.3, 2.6, 1.2, "Question", { icon: "ChatText", kind: "soft" })
  .box("g1", 4.0, 0.3, 3.4, 1.2, "Gate 1\nattack? private data?", { icon: "ShieldCheck", kind: "main" })
  .box("s", 9.0, 0.3, 2.6, 1.2, "Search\nby role", { icon: "MagnifyingGlass", kind: "plain" })
  .box("w", 12.6, 0.3, 2.4, 1.2, "Writer", { icon: "PencilLine", kind: "plain" })
  .box("g2", 8.6, 3.2, 3.4, 1.2, "Gate 2\nis the file clean?", { icon: "FileMagnifyingGlass", kind: "main" })
  .box("g3", 12.3, 3.2, 2.7, 1.2, "Gate 3\nnumbers, source", { icon: "CheckCircle", kind: "main" })
  .box("g4", 4.0, 3.2, 3.4, 1.2, "Gate 4\nthe clause itself", { icon: "FileText", kind: "hot" })
  .box("a", 0, 3.2, 2.6, 1.2, "Answer", { icon: "ChatCircleText", kind: "soft" })
  .arrow("q>g1").arrow("g1>s").arrow("s>w").arrow("w>g3").arrow("g2>s", "policies")
  .arrow("g3.bottom>a.bottom", "all right", { kind: "main", via: [[13.65, 5.3], [1.3, 5.3]] })
  .arrow("g3.bottom>g4.bottom", "something is wrong", { kind: "hot", dash: true, via: [[12.9, 4.85], [5.7, 4.85]], from: 0.222, size: 18 })
  .arrow("g4>a");

sheets["aws"] = new Sheet(REF, "The copilot in AWS", "Nothing waits, so nothing costs while nobody asks", 6)
  .box("sofia", 0, 2.2, 2.4, 1.2, "Sofia's team\nin the dashboard", { icon: "Headset", kind: "soft", size: 22 })
  .zone("Your AWS account", 3.5, 0, 11.5, 5.9)
  .box("cf", 3.9, 2.2, 2.7, 1.2, "CloudFront\n/copilot/*", { icon: "GlobeHemisphereWest", kind: "main" })
  .box("fn", 7.9, 2.2, 2.7, 1.2, "Lambda\nour code", { icon: "Lightning", kind: "hot" })
  .box("vec", 12.0, 0.6, 2.7, 1.1, "S3 Vectors\nsearches", { icon: "MagnifyingGlass", kind: "plain" })
  .box("llm", 12.0, 2.25, 2.7, 1.1, "Bedrock\nwrites", { icon: "PencilLine", kind: "plain" })
  .box("cw", 12.0, 3.9, 2.7, 1.1, "CloudWatch\nprice, alarms", { icon: "Bell", kind: "plain" })
  .box("s3", 7.9, 4.5, 2.7, 1.1, "S3\npolicies", { icon: "Files", kind: "dark" })
  .arrow("sofia>cf").arrow("cf>fn").arrow("fn>vec.left", "", { via: [[11.3, 2.8], [11.3, 1.15]] }).arrow("fn>llm").arrow("fn>cw.left", "", { via: [[11.3, 2.8], [11.3, 4.45]] })
  .arrow("s3>fn", "publish.txt", { dash: true });

const books = (x, y, w, rows, seed) => {   // a bookcase, y is the floor
  const cols = [G, G2, O, SUN, BOX2, G4, SL]; let out = rect(x, y - rows * 104 - 18, w, rows * 104 + 18, BOX2, 6) + rect(x + 12, y - rows * 104 - 6, w - 24, rows * 104 - 6, "8A5A2B", 2), n = seed;
  const next = (k) => (n = (n * 73 + 41) % 997) % k;
  for (let r = 0; r < rows; r++) {
    const base = y - 14 - r * 104;
    for (let bx = x + 20; bx < x + w - 44;) { const bw = 16 + next(16), bh = 54 + next(28); if (next(9) > 0) out += rect(bx, base - bh, bw, bh, cols[next(7)], 2) + rect(bx + 3, base - bh + 12, bw - 6, 5, W); bx += bw + 3; }
    out += rect(x, base, w, 14, BOX2);
  }
  return out;
};
const scenes = {
  cover: scene(map({ seed: 55, ground: 660, floor: "DCE9E3" }), rect(60, 90, 1480, 580, "CFE2D9", 10),
    books(110, 660, 410, 4, 3), books(1080, 660, 410, 4, 8),
    rect(640, 120, 320, 90, G, 12), text(800, 180, "ASK HERE", 44, W),
    person(800, 800, { s: 1.35, skin: 2, hair: "bun", shirt: G2, pants: INK, glasses: 1, left: [-86, -210], right: [92, -205], bust: 1 }),
    rect(570, 640, 460, 190, BOX, 6), rect(540, 612, 520, 34, BOX2, 8), rect(610, 676, 170, 120, "C8925A", 6), rect(820, 676, 170, 120, "C8925A", 6),
    rect(590, 584, 120, 28, G, 4), rect(600, 558, 104, 26, O, 4), rect(588, 534, 112, 24, SUN, 4), paper(870, 470, 120, 136, 5, 8, W),
    bubble(920, 250, 300, 96, text(1070, 316, "Clause 1.2", 40, INK), W, 0.12),
    person(440, 870, { s: 1.15, skin: 3, hair: "long", shirt: O, pants: INK, headset: 1, right: [84, -160], left: [-40, -80] }),
    person(1160, 870, { s: 1.15, skin: 1, hair: "short", kurta: MI, shirt: W, pants: INK, look: -1, left: [-78, -150], right: [40, -80] })),
};

const deck = async (d, sheets) => {
  await d.cover("The New Ask", "An AI copilot that shows its sources and can say “I do not know”", "Welcome. Ask: who has used a chatbot of a shop that made you angry? What did it do? Collect three answers, you will need them in the middle of the lesson.");
  d.part("Before you build");
  await d.story("“Can we have a chatbot?”", { who: "Daniel Fernandes", role: "CTO, Meridian Retail", icon: "User", quote: "Like ChatGPT, but for us. You have six weeks.", facts: [["ChartBar", "48%", "of the tickets are about refunds and returns, 15 minutes each."], ["Translate", "63%", "are not in English. Nobody had mentioned it."], ["CurrencyInr", "₹180,000", "for wrong promises last quarter."]] }, "The message holds a solution and no problem. The numbers on the right came from four talks and one look into the data. Ask the group which question they would have asked first.");
  await d.compare("Two ways to begin", { icon: "XCircle", head: "What everybody does", items: ["Choose a model", "Build a demo in a week", "Give it to all customers", "Wonder why nobody uses it"] }, { icon: "CheckCircle", head: "What works", items: ["Ask what the worst mistake is", "Write the problem with a number", "Start with five colleagues", "Say what version 1 does not do"] }, "For Meridian a wrong answer is much worse than no answer. This one sentence decides the whole design.");
  d.part("How it works");
  await d.diagram(sheets["rag"], "The model has never seen Meridian's rules. It writes what sounds probable: 30 days. So we give it the page first. Go through the numbers one to four.");
  await d.chart(sheets["cuts"], [["Scissors", "Cut where the meaning ends", "Here one rule is one clause."], ["Tag", "Give each piece its title", "“Within 10 days” alone says nothing."]], "Big mixed pieces always hold some word that fits. So the copilot answers when it should say no. These numbers belong to our documents. Yours will differ, so measure.");
  await d.diagram(sheets["map"], "Vector search asks who lives nearby. Keyword search looks for the same words. Codes such as MR-KIT-0058 need the second, sneakers and shoes need the first. We use both and add the places. The orange dot is a question of a customer.");
  await d.chart(sheets["words"], [["Coffee", "61 pairs of words", "“Wallet” means Meridian credit."], ["Users", "Written by the support team", "No model from outside can know this."]], "Twenty percentage points without one line of code. The best improvement often sits in the next room.", { title: "The language of the house" });
  d.part("Honest and safe");
  await d.chart(sheets["tune"], [["Scales", "A business decision", "Bring this table to Sofia, not your opinion."], ["ListChecks", "Collect every no", "The list shows which rule is missing."]], "Search always finds something. Best does not mean good. The evidence says how much of the question a clause covers. Below the limit we say that we do not know.");
  await d.diagram(sheets["gates"], "Gate 1 cleans the question. Gate 2 looks at files, which are a door into the prompt as well. Gate 3 checks numbers and sources with normal code. Gate 4 is the spare tyre: the clause, word for word.");
  await d.code("A small check, a big mistake less", `check_answer("Returned within 30 days.", ["returns 1.1"])
[]
>>check_answer("Returned within 45 days.", ["returns 1.1"])
>>['number_not_in_source 45']
check_answer("I have refunded the customer.", ...)
['claims_an_action']`, [["Hash", "Every number", "must stand in the clause that is cited."], ["HandPalm", "No claims", "It can explain, it cannot act."], ["Eye", "Not found", "A wrong word. That is why we show the source."]], "Invented numbers are the most expensive mistakes and the easiest to find. No second model is needed for this.", { file: "copilot/guard.py" });
  await d.cards("What can happen at worst?", [["HandPalm", "It has no hands", "It cannot pay, send or change anything."], ["Lock", "It has not seen it", "Rules for managers are filtered before the search."], ["Person", "A person reads first", "Sofia's team decides what the customer hears."]], "Attacks will pass: we show one in lab 5.4. So do not ask how to stop all of them. Ask what happens when one works.", { hot: 0 });
  d.part("Measure and show");
  await d.chart(sheets["overfit"], [["GraduationCap", "96% was a feeling", "We had repaired exactly our own questions."], ["Archive", "76% is the truth", "From the half that lay in the drawer."]], "Overfitting, as with a pupil who knows the practice exam by heart. Split the questions on the first day and tell the customer the number from the drawer.");
  await d.photo("In the page that is open anyway", "screen-copilot.jpg", [["ChatText", "The question", "As the customer said it."], ["FileText", "The source", "One click shows the clause."], ["Prohibit", "An honest no", "No rule for students. Noted for Sofia."]], "Same login, same page. If it were a new window, nobody would open it after the first week. That is what Daniel said.");
  await d.diagram(sheets["aws"], "Pay for questions, not for waiting. Sofia changes a text file and publishes all of them together with one small file. Every answer writes its price into the log.");
  await d.steps("Ten minutes in front of the board", [["User", "A person", "3,400 rupees for one wrong promise."], ["Keyboard", "A real question", "Sofia types it, not you."], ["Prohibit", "An honest no", "Show the limit yourself."], ["ChartBar", "The numbers", "Also the one that is not good yet."], ["HandHeart", "What you need", "Five people, four weeks."]], "Experienced people get nervous when everything works in a demo. Show the limit before somebody finds it.", { sub: "A demo is a story with one person in it" });
  await d.closing("What to remember", [["Question", "A solution in the request means the problem is missing"], ["MagnifyingGlass", "Most of the quality comes from the search"], ["Scales", "“I do not know” is a feature"], ["Lock", "What the model has not seen, it cannot tell"], ["GraduationCap", "Tell the number of the new questions"]], "Lab 5.1: talk to Sofia, Daniel, Meera and Grace", "The project is a second copilot for Grace's finance team. The code is given. The work is discovery, documents, questions and the demo.");
};
module.exports = { sheets, scenes, deck, book: { mark: "M05", title: "The New Ask", sub: "An AI copilot for support that shows its sources and can say “I do not know”" } };
