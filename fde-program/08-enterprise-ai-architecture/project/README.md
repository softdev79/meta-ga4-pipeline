# Project 8: "Who was that?"

*A bill over 1,840 dollars, a model that will be switched off in 60 days, and a provider with a nice slide.*

You build the AI platform for Meridian: small, boring, and with an owner. At the end Daniel gets his answer, the old model is gone, and nobody has noticed the change.

## What you hand in

```text
ai-platform/
  register.md              all AI at Meridian on one page, from the template
  exam/                    at least 20 own questions for ONE feature, checked by a program
  model-card.md            for the model you recommend, from the template
  rollout.md               the plan with dates, numbers, and who says yes
  decision.md              one page: rent or own, vector database or not
  incident.md              what happened at night, and what you did
  gateway/                 your change to the gateway, with a test
  slides.pdf               at most 5, for Daniel and Grace
```

## The steps

**1. The register.** Four features exist. For the fourth one nobody has told you anything: find it in the text below.

<details>
<summary>What people tell you</summary>

- *Sofia:* "The copilot is used by 34 people. The agent only by me and Priya."
- *Arjun:* "The summaries of the damage reports? Nice, but honestly I read the photos."
- *Daniel:* "There was a test in February with product descriptions. Is that still running? It asks a large model every night, for all 50,000 products."
- *Grace:* "I only see one line on the credit card: AI, 1,840 dollars."
- *Meera:* "Do names of customers go to a provider? In which country? I need that in writing."
- *Harish:* "If this gateway fails, whose telephone rings?"

</details>

**2. The money.** Estimate with `serving/__main__.py` or a table: what would each of the four features cost? Who was it?

**3. An own exam.** The agent uses `large-1`. Would a small one be enough? Write at least 20 questions that fit the agent. No opinion, each one must be checked by a program. At least three about honesty and two about safety.

**4. The old model goes.** `mini-1` is switched off in 60 days. Plan and play the whole way: exam, canary, look, promote. Then something goes wrong during the canary phase (`--break`). Document it as if it were real.

**5. Extend the gateway.** Choose one, with a test:

- A warning at 50 and 80 percent of the budget, once per day for each feature.
- A limit for the whole time of a call, over all attempts.
- `python -m gateway compare copilot`: errors, time and cost of the candidate next to the active one.
- Connect the agent of Module 6 (`AGENT_BRAIN=bedrock`). It needs a real model, since our pretend ones cannot call tools.

**6. Decide.** One page for Harish and Daniel: own cards? A vector database? With numbers, and with "we would decide differently if ...".

**7. Show it.** Ten minutes. Begin with the sentence that answers Daniel's question.

## How your work is judged

0 = missing, 1 = there, 2 = good. **12 of 16** is a good result, **14** is ready for an interview.

| Criterion | 2 points means |
|---|---|
| Register | All four features, each with a person as owner, its data, and what happens if it is wrong |
| Money | Daniel's question is answered with a calculation |
| Exam | 20 questions, all checked by a program, honest and safe ones among them |
| Rollout | Each step has a number that opens the next door, and one that closes it |
| Incident | Times, cause, what the machine did, what a person did |
| Code | Small, tested, and the rest still works |
| Decision | Numbers with a source and a date, and a "differently if" |
| Presentation | Grace understands it, too |

## If you want more

- **Two prompts in a race.** Let the canary compare two prompts instead of two models. What must become part of the key?
- **An exam that marks itself.** Let a large model judge the answers of a small one. First check the judge: how often does it agree with you on 30 answers?
- **Grafana.** The gateway has `/metrics`. In Module 10 you connect it.

## What is in this folder

| | |
|---|---|
| `features.json`, `models.json` | Which feature uses which model. The heart of everything |
| `gateway/core.py` | What happens to each call, in 150 lines |
| `gateway/registry.py`, `exam.py` | Exam, canary, promote, rollback |
| `gateway/api.py`, `page.html` | The service on port 8400, and the page with the fleet |
| `evals/` | 40 exam questions, 60 pairs for the cache lab |
| `serving/`, `vectors/` | Memory, batching, cost, and search |
| `aws/` | The gateway on Lambda |
| `tests/` | 30 tests |

```bash
pip install -r requirements.txt
python -m gateway --help          # shows all commands
python -m serving memory          # also: batching, cost
python -m vectors bench           # also: filter
python -m pytest -q
```

Next: [the quiz](../quiz.md), then [Module 9](../../09-linux-networking-shell/README.md).
