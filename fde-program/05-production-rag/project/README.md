# Project 5: From "we want AI" to Thursday

*Time: 16 to 20 hours. Cost: 0, or a few cents if you use a real model. Do the labs first.*

Grace calls. "I have heard good things from Sofia. My team has the same problem. Every day the stores ask us how to book things: petty cash, broken items, who may sign a bill. Can we have one, too? Priya would like to see it on Thursday, with the store managers."

A second copilot for the same company. You have the code. So the code is not the work this time.

## What you hand in

```text
finance-copilot/
  README.md                  how to start it, and the numbers
  docs/discovery.md          your questions, the answers, the problem in one breath
  docs/prd-lite.md           one page
  policies/*.md              6 to 10 documents, with passports
  evals/golden.jsonl         at least 40 questions, half of them in the drawer
  docs/evaluation.md         from the template, with at least 3 changes
  docs/demo-script.md        and a recording of your demo, 10 minutes at most
  docs/four-weeks.md         what happens after Thursday
```

Take the code in this folder as it is. Change it only where you have a number that says why.

## The steps

**1. Discovery.** Find a real person who does bookkeeping, runs a shop or organises something with rules: a hostel, a club, a library. Talk for 30 minutes. If you find nobody, play both sides: write ten questions first, then open the answers.

<details>
<summary>What Grace and two store managers say</summary>

- *Show me yesterday.* 23 calls from stores. Eleven about petty cash, five about broken goods, four "who may sign this", three others.
- *How do you answer?* "From my head. And from a PDF of 2024, 41 pages. Half of it is no longer true."
- *What is the worst wrong answer?* "Somebody pays a supplier in cash above the limit. That is a problem with the tax office, not with me."
- *Who may see what?* The approval limits of the managers are not for the shop assistants.
- *A store manager in Nashik:* "I call because then it is Grace's fault and not mine."
- *A store manager in Pune:* "Between 12 and 2 nobody answers. The customer stands there."
- *Language?* "Marathi, if I am honest."

</details>

**2. The page.** PRD-lite. The sentence of the manager in Nashik is important. What does it mean for your copilot?

**3. The documents.** Write 6 to 10 short policies for what you have learned: petty cash, broken goods, signatures, supplier bills, travel and so on. Numbered clauses, passport on top. At least one document is only for managers, and one is old and must not be read. Put one contradiction in, find it with your tests, and write how you solved it with "Grace".

**4. The questions before the tuning.** At least 40, all kinds from lesson 5.8, at least 10 without an answer. Let somebody else write ten of them. Half go into the drawer.

**5. Measure, change, measure.** Glossary, limit, cut, and if you like a real model. At least three changes in the evaluation sheet, one of which you took back.

**6. Attack it.** Ten attacks of your own. Document those that pass, and why they do no harm, or what you changed.

**7. Thursday.** Ten minutes in front of at least two people. One plays Grace, one a store manager who does not want it. Record it. Afterwards write down the question you could not answer.

**8. The four weeks after.** Who, how many, what you measure, and at which number you **switch it off**.

## How your work is judged

0 = missing, 1 = there, 2 = good. **12 of 16** is a good result, **14** is ready for an interview.

| Criterion | 2 points means |
|---|---|
| The problem | One breath, with a number, and no word about AI |
| The page | It says what version 1 does not do, and why |
| Documents | Passport, owner, readers. The old one stays out |
| Questions | From real life, other people's words, enough without an answer |
| Honest numbers | The number from the drawer stands first, with its width |
| Safety | You can say what happens at worst, not only what is blocked |
| The demo | A person, a real question, the limit shown by yourself |
| After Thursday | Few people, a doubter, and a number for stopping |

## If you want more

- **Marathi or Hindi.** Ask in one of these languages. The offline brain cannot do it, a real embedding model can. Measure it with 15 questions, translated by a person.
- **A judge.** Let a second model compare answers with the right ones. How often do you disagree with it?
- **No model at all.** Would a good search page alone be enough for Grace? Find an honest way to test that.

## What is in this folder

| | |
|---|---|
| `copilot/pipeline.py` | The way of one question. Read this file first |
| `copilot/documents.py` | Reads policies, checks the passport, cuts |
| `copilot/index.py`, `text.py`, `embed.py` | The two searches and Meridian's words |
| `copilot/generate.py` | The three writers and the letter to the model |
| `copilot/guard.py` | The gates before and after the model |
| `copilot/evals.py` | The exam, the comparison and the tuning |
| `copilot/api.py`, `auth.py`, `traces.py` | The web service, the login, the memory |
| `policies/`, `evals/` | The book, and the questions about it |
| `aws/` | Lambda, S3, S3 Vectors, Bedrock and the alarms |
| `tests/` | 60 tests, a few seconds |

```bash
pip install -r requirements.txt
python -m copilot ingest
python -m copilot ask "How long can shoes be returned?" --explain
python -m copilot eval          # also: compare, tune, review
python -m copilot serve         # port 8100
python -m pytest -q
```

Next: [the quiz](../quiz.md), then [Module 6](../../06-agents-integration/README.md).
