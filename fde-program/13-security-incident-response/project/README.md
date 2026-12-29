# Project 13: The green pen

*Meera: "On Thursday I have to sign, or not. Send me what you have. I do not read adjectives. And please do not write that you take security very seriously."*

You prepare the sign-off for Meridian, as you would for a real client.

## What you hand in

```text
sign-off/
  threat-model.md        one drawing with red lines, 15 threats, the top five with proofs
  portal/                the portal of the agency, ten holes closed, one commit for each
  account/               audit before and after, with dates
  parts/                 the list of parts, findings, decisions
  incident/              journal, report, 60 seconds for Priya, the letter, four causes
  personal-data.md       which data, why, until when
  readiness.md           24 lines with proof and date, and what you accept
  questionnaire.md       twelve answers
```

## The steps

**1. The first talk.** Before you repair anything: an hour with Meera. A friend plays her. What would worry her? Which certificates does the client need? What happened last time?

**2. The threat model** (lab 13.1). For *your* Meridian, as you have built it.

**3. The portal** (lab 13.2). Close the ten holes. Then write half a page for the agency: friendly, exact, without showing off. They should want to work with you again.

**4. The account** (lab 13.3). Audit, close, audit.

**5. The parts** (lab 13.5). Scan everything, decide about each finding.

**6. The morning** (lab 13.6). The three texts and the causes.

**7. A real change.** Choose one weakness of our own system, and close it in code, with a proof before and after:

- `verify-full` to the database (lab 13.4)
- a secret header that proves that a visit comes from our own CloudFront distribution
- a second factor for the dashboard, at least for managers
- an alarm when somebody makes a new access key (EventBridge → SNS, with Terraform)
- backups copied into a second account

**8. The review.** Fill in the [readiness review](../templates/readiness-review.md). For most lines, you have a proof in an earlier module. Search for it. Where you have none, write "not yet" and a date.

**9. The meeting.** 20 minutes with "Meera". She chooses three lines and says: "Show me."

<details>
<summary>What Meera asks</summary>

- "Who can delete the database? By name, please."
- "Kavya leaves the company on Friday. What happens at 18:00?"
- "What does the copilot know about me? Can you delete it?"
- "How would you notice if *you* were the thief?"
- "What did you find and not repair? Why?"
- "When did you last change this password? And did anything break?"

</details>

## How your work is judged

0 = missing, 1 = there, 2 = good. **12 of 16** is a good result, **14** is ready for an interview.

| Criterion | 2 points means |
|---|---|
| Threat model | Fits your system, sorted by numbers, one good question from somebody outside |
| Portal | 0 of 10 open, all tests green, one reason for each commit |
| Account | Before and after, no HIGH left, or a reason with an end date |
| Parts | Each finding has a decision. Everything in the pipeline is pinned |
| Incident | 14 of 14, right clocks, "certain" and "we think" are separated |
| Texts | Priya understands the 60 seconds, and the letter helps the customer |
| Change | A real weakness, closed, with a proof that the check can also say no |
| Honesty | Accepted risks with an owner at the client. Not a single "yes" without a proof |

## If you want more

- **A lock for regions.** Write the service control policy of lesson 13.3, and test it in an organization with an empty account.
- **A canary.** Put a user without any rights into your account, and an alarm on each use of its key.
- **The eleventh hole.** Build a new one into the portal, write the attack for it, and give it to a friend.
- **The agent as the entrance.** Do lab 13.1 again, only for the AI: which texts from outside does it read, and what could they make it do?
- **Automatic answer.** A small Lambda that switches off a user when it suddenly works in a foreign region. What could go wrong with it?

## What is in this folder

| | |
|---|---|
| `leaky-portal/` | The portal with ten holes, ten attacks, tests, and a solution |
| `aws-audit/` | Nine areas of an account, only reading. `--practice` works without an account |
| `tls-lab/` | A real database, an impostor, and two ways to visit them |
| `scan/` | Scanners for packages, images, settings and secrets, with accepted risks |
| `ir-drill/` | The case of 17 December, and `contain.py` for the first hour |

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r leaky-portal/requirements.txt -r aws-audit/requirements.txt -r ir-drill/requirements-test.txt "moto[all]"
(cd aws-audit && python -m pytest -q .)
(cd ir-drill && python -m pytest -q .)
(cd leaky-portal && python -m pytest -q tests)     # red, until you have closed the holes
```

Next: [the quiz](../quiz.md), then [Module 14](../../14-capstone-hiring/README.md).
