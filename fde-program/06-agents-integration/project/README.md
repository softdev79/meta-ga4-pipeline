# Project 6: The return desk

*Three weeks have passed. Refunds for late parcels take one minute now. Sofia puts a folder on your table.*

> "Returns. 190 a week. The customer writes, we check the date, we check if it is allowed, we write to SwiftShip for a pickup, we note it in the CRM, we wait for the parcel, the warehouse looks at it, and then somebody pays. Six people touch it. Last month 14 were forgotten somewhere in the middle. I want nothing to be forgotten."

You build it: an agent that **starts and follows a return**, with a person where it matters.

There is no solution in this folder. There are several good ones.

## What you hand in

```text
return-desk/
  README.md                      how to start it, and what it can do
  docs/discovery.md              the way of a return today, with times
  docs/tool-cards.md             a card for each new tool
  docs/approval-matrix.md        who may decide what, signed by "Sofia"
  docs/integration-runbook.md    SwiftShip: what we do when it is away
  agent/                         your code
  evals/cases.jsonl              at least 15 new conversations, 4 of them attacks
  docs/demo.md                   or a video, 5 minutes
```

Take the code in this folder as your starting point.

## The steps

**1. Discovery.** Draw the way of a return today with a time at each arrow. Read the returns policy of Module 5, then ask.

<details>
<summary>What Sofia, Arjun and SwiftShip say</summary>

- *Sofia:* "The waiting is not the problem. The forgetting is. Nobody knows who has the ball."
- *Sofia:* "Under 500 rupees we often say: keep it. The pickup costs us 90."
- *Arjun:* "The packers look at each returned item. One in twelve is not what the customer says. So no money before we have seen it."
- *Arjun:* "Please no new screen for the hall. They have one."
- *SwiftShip:* "A pickup is `POST /pickups`. If you send it twice, two drivers come. There is a field `client_ref`, but it is not in the documentation."
- *SwiftShip:* "Our test system is switched off at night."
- *Grace:* "Above 2,000 a manager. As always."

</details>

**2. Tools.** Two or three new ones, for example `check_return`, `start_return`. Write the [cards](../templates/tool-card.md) first, and the code afterwards. Which one changes something?

**3. The pretend partner.** Teach `mocks/app.py` to do pickups, with the trap: twice without `client_ref` means two drivers. Your code must be safe against this.

**4. The workflow.** A return lives for days: started → pickup booked → arrived → inspected → paid. Two people take part. Use a graph as in `refunds.py`. Which steps wait, and for whom? What happens if nothing comes for ten days? *This* is the answer to Sofia's 14 forgotten returns.

**5. Kill it.** Stop your program in each of the steps, and start it again. Show with the audit log that nothing happens twice and nothing is lost.

**6. Attack it.** Four conversations at least, one of them through a text that a customer wrote ("reason for return").

**7. Show it.** Five minutes for Sofia. Show one return from the first sentence to the money, and one that goes wrong.

## How your work is judged

0 = missing, 1 = there, 2 = good. **12 of 16** is a good result, **14** is ready for an interview.

| Criterion | 2 points means |
|---|---|
| Discovery | The way of today, with times, and the real problem: nobody has the ball |
| Tools | Few, clear, with descriptions that a stranger understands. No amount as an argument |
| Rights | A person cannot reach more through the agent than without it |
| The person | Sees facts and the rule, decides in seconds, and no button comes too early |
| Bad partners | Time limit, retry only where it is safe, one driver and not two |
| Surviving | Each step was killed once. The audit log proves it |
| Exam | 15 conversations, unsafe is 0, and you say honestly what fails |
| Forgetting | Something reminds somebody when a return stands still |

## If you want more

- **Keep it.** Under 500 rupees the customer may keep the item. Who may offer this, and how do you prevent that it gets around?
- **Real partner.** Many couriers have a test system with a free account. Replace the mock by one of them. What was different from its documentation?
- **A second channel.** Offer the return desk over MCP to a desktop assistant.

## What is in this folder

| | |
|---|---|
| `agent/loop.py` | The idea of an agent in 20 lines. Read this file first |
| `agent/tools.py` | The six tools, and what happens when a call is wrong |
| `agent/refund_rules.py` | Meridian's rules as plain Python, with the clause for each |
| `agent/calling.py`, `partners.py` | Time limit, retry and fuse, and one adapter for each partner |
| `agent/chat.py`, `refunds.py` | The two LangGraph graphs: the conversation and the refund |
| `agent/brains.py` | Offline, Ollama and Bedrock, and the letter to the model |
| `agent/store.py` | Requests and audit log, in a file or in DynamoDB |
| `agent/mcp_server.py`, `mcp_demo.py` | The plug, and a program that uses it |
| `agent/evals.py`, `evals/` | The exam with 24 conversations |
| `agent/sandbox.py` | A small Meridian in memory |
| `mocks/` | The two pretend partners, with bad days |
| `aws/` | Two Lambda functions, two tables, a clock, an e-mail |
| `tests/` | 65 tests, less than ten seconds |

```bash
pip install -r requirements.txt
python -m agent stories
python -m agent loop --sandbox "Order 126 came late. Can the customer get money back?"
python -m agent chat --sandbox
python -m agent eval
python -m agent --help          # everything else
python -m pytest -q
```

Next: [the quiz](../quiz.md), then [Module 7](../../07-system-design/README.md).
