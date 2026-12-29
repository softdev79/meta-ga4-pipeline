# Capstone: New client, full simulation

*A new client. Five days. No solution in any folder, because nobody has one.*

You take one of three clients from the first mail to a decision on Demo Day. Afterwards the whole thing goes into your portfolio.

| Client | The mail says | Start |
|---|---|---|
| **Kestrel Logistics** | "We want an AI chatbot for the phones" | `python -m fdelab play kestrel` |
| **Sahyadri Health** | "We want an AI that predicts who will not come" | `python -m fdelab play sahyadri` |
| **Bluepeak Insurance** | "We want an agent that decides and pays" | `python -m fdelab play bluepeak` |

The command runs in [`fde-lab/`](../../fde-lab/README.md). Do not open the scenario files, and do not run `teach`.

## The rules

1. **Five working days**, in one piece. If you have a job or college: ten half days in two weeks, but then with the same dates for the whole time
2. **At the most 1 USD** on your AWS account. It has to fit into the free plan
3. Everything from Modules 1 to 13 may be used again. Say what is old and what is new
4. AI may help you program. You must be able to explain each line
5. Only the invented data from the Lab. No data of real people
6. Attack only with a signed permission

## The days

| Day | Do | Lab |
|---|---|---|
| **Monday** | Talk, look at the data, half a page to the client | [14.1](../labs/lab-14-1-a-room-full-of-strangers.md) |
| **Tuesday** | One thin line through everything, on the internet | [14.2](../labs/lab-14-2-one-thin-line.md) |
| **Wednesday** | Somebody uses it, you are silent. Repair three things | [14.3](../labs/lab-14-3-hands-off.md) |
| **Thursday** | Red team in the morning, door closed at 14:00, backup, runbook, recording | [14.4](../labs/lab-14-4-one-hour-as-an-enemy.md) |
| **Friday** | Two rehearsals, Demo Day, decision, handover | [14.5](../labs/lab-14-5-with-a-clock.md) |
| the two weeks after | Portfolio and interviews | [14.6](../labs/lab-14-6-shop-window-and-practice.md) |

Fill in the [plan](../templates/five-day-plan.md) on Sunday evening. The journal inside it takes five minutes a day.

## What you hand in

```text
capstone/
  README.md            shop window: what for whom, picture, start with one command
  plan.md              the plan with the third column filled in, and the journal
  discovery/           notes, answers from the data with the query, the half page, lab report
  design.md            one drawing, three decisions with reasons, costs
  app/                 the code, with tests. With AI: twenty cases with answers and the result
  redteam/             permission, their report, what you repaired, what is open. And your report about them
  demo/                script, slides, recording, sheets of the panel
  handover/            runbook, limits, access, the mail to the client
  case-study.md        two pages for the portfolio
```

## How your work is judged

0 = missing, 1 = there, 2 = good. **12 of 16** is a good result, **14** is ready for an interview. Let somebody else fill it in, not you.

| Criterion | 2 points means |
|---|---|
| The problem | It is not the one from the mail. Proved with people *and* with data |
| The number | One number that should change, measured today, and how it will be measured again |
| The choice | The smallest thing that helps one named person. It says what was left out, and why |
| It runs | On the internet, with the client's data, started by somebody else with your README |
| Quality | Tests. With AI: a number, cases that must not be answered, a person for difficult ones |
| Red team | Attacked by somebody else, red ones closed and tried again, open ones listed |
| Demo Day | A stranger can say in one sentence what it does. Bad weather was shown |
| The ending | A decision with a date, a handover in which the other person typed, nothing left running |

And your report from the FDE Lab: 60 of 100 points is solid for a first try, above 75 is very good.

## Without a class

You learn alone? That works, too:

- **People of the client:** the FDE Lab plays them, offline
- **User on Wednesday:** anybody. The card with the task is enough. Somebody from your family does it well
- **Red team:** ask in a forum or a student group: "I attack yours, you attack mine". Or take two days off and attack yourself
- **Panel:** three people, or a recording with the [sheet](../templates/panel-sheet.md)

## For teachers

- `python -m fdelab teach NAME` prints the cards of all people. So you or your students can play them live. That is more fun than any computer
- Three groups with the same client on Demo Day show best that there are several good answers
- Mix the red teams across clients
- Invite somebody from outside. Give them the sheet, not the solution

## If you want more

- The second client, but in **two** days. What do you cut?
- The same client with a new mail in week two: "We have been bought. It has to run in the other company's cloud." What does it cost to move?
- Let the FDE Lab use a real language model (`--brain ollama` or `--brain bedrock`). How do the talks change?
- Offer a real small business around you two days of your time. Ask first, promise little, and keep what you have promised

## What is in this folder

| | |
|---|---|
| `redteam/redteam.py` | The polite attacker: only reads, slow, asks for the permission |
| `interview/` | 109 questions from all modules, a trainer, sheets for a friend |
| `tests/` | Tests for both |

```bash
pip install "pytest>=8" "fastapi>=0.115" "httpx2>=2" "uvicorn>=0.30"
python -m pytest -q tests
python -m interview --help
```

Next: [the quiz](../quiz.md), and then: a real client.
