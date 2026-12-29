# Project 12: The worst day

*Daniel: "In two weeks I sit in front of the board. They will ask me: What happens to us if Amazon has a bad day? I do not want to say: we have backups."*

You write the plan that he can put on the table, and you prove it. A plan that nobody has tried is a story.

## What you hand in

```text
worst-day/
  slo.md                 what we promise, with names of those who agreed
  plan.md                the plan, page 1 readable for somebody who was asleep
  runbooks/              at least three, each one tried by another person
  drills/                game day report, restore drill, raw output of the tools
  change/                one weakness that you repaired: code, before, after
  review.md              a post-incident review, blameless
  board.pdf              one page for the board, no technical word
```

## The steps

**1. The red pen.** Print the drawing of Meridian (yours from Module 7, or `11-aws-terraform/images/architecture.png`). Cross out box after box. For each one: nothing, less, or dark? How long? What is lost? Do not forget people, passwords and certificates.

**2. The talk.** Negotiate the promises with Priya and Daniel ([SLO sheet](../templates/slo-sheet.md)). A friend plays them, and wants "100%, and free". You need a table with prices, not a lecture. Play it, or ask the persona in the FDE Lab.

**3. The list of the forgotten.** What of Meridian is only on the disk of the server (lesson 12.4)? Decide for each thing: copy, move, or accept the loss.

**4. One weakness, repaired.** Choose the one that is worth most, and repair it in code. Ideas:

- the notes of the agent go to S3 each hour, and come back by themselves on a new server
- backups and images are copied into a second region, with Terraform
- the shop can be switched to "only cash on delivery", and it works although the dashboard is down
- an alarm on burn rate, fast and slow
- the dashboard says honestly that it cannot reach something, instead of showing an empty list

Measure before and after, with the same experiment.

**5. The game day.** All seven experiments, two of your own, your sentences written *before*. With at least one other person.

**6. The restore.** With a clock. In RDS (lab 12.6), or with `replica.py oops` and an honest "estimated" for the real one.

**7. The surprise.** Give a friend this sentence: "Break something in my cluster while I am having lunch, and do not tell me what." (They may use `10-docker-kubernetes/project/broken/broken.sh break 0`.) You repair it with your own runbooks. Afterwards you write the review of it: clock, causes, changes.

**8. The board.** Five minutes. One page. Which three things can happen, what they cost, what we do, what we knowingly do *not* cover. Daniel must be able to give the talk without you.

<details>
<summary>What the board asks</summary>

- "Can you guarantee this?" (Never say yes. Say when it was last tried.)
- "Our competitor has two data centres. Why don't we?" (Four ways, four prices. What does half a day cost us, and how often?)
- "What if somebody does it on purpose?" (Backups in another account. More in Module 13.)
- "What is the one thing you would buy?"
- "And if you leave us?" (Who has tried the runbooks?)

</details>

## How your work is judged

0 = missing, 1 = there, 2 = good. **12 of 16** is a good result, **14** is ready for an interview.

| Criterion | 2 points means |
|---|---|
| Promises | Different for different things, with a price, agreed by a person with a name |
| Honesty | Each number has a date, or the word "estimated" |
| Plan | Page 1 works for a stranger at 3 a.m. |
| Runbooks | Three, each one followed by another person without your help |
| Game day | Sentences before, a surprise, a repair, the same experiment again |
| Repair | A real weakness, measured before and after |
| Review | At least three causes, none of them "not careful", changes with name and date |
| Board | One page, no technical word, says what is *not* covered |

## If you want more

- **Build Meridian in a second region**, completely, with a stopwatch: `terraform apply` with another region. What was tied to us-east-1?
- **Fencing.** Extend `replica.py` so that the old server cannot start as the boss again.
- **Three guards.** Write a small vote: two of three must agree before the takeover.
- **A budget as a gate.** The release robot of Module 11 refuses if the budget is empty, except for repairs.
- **Read three real reports** of big companies, for example [GitLab 2017](https://about.gitlab.com/blog/2017/02/10/postmortem-of-database-outage-of-january-31/) and [AWS 2025](https://aws.amazon.com/message/101925/). Which of our lessons is in each?

## What is in this folder

| | |
|---|---|
| `sums/` | Five calculators: chain, budget, alarms, cells, overload |
| `replica-lab/` | Two databases, a power cut, split brain, a deletion and the rescue |
| `gameday/` | Seven experiments on the cluster of Module 10, with a report |
| `two-regions/` | One order desk in two regions, pretended or real |
| `restore-drill/` | Bring back the database of Module 11 beside the original |
| `tests/` | Tests for all of it |

```bash
pip install -r requirements.txt -r tests/requirements.txt
python -m pytest -q tests          # about 15 seconds, no account
```

Next: [the quiz](../quiz.md), then [Module 13](../../13-security-incident-response/README.md).
