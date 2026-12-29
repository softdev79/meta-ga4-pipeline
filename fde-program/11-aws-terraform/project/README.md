# Project 11: The second place

*Harish: "Live is running. Good. Now I want a second one, for testing. The same, but for a tenth of the money. And I want nobody to mix them up, ever."*

A second environment sounds boring. It is the exam for your infrastructure code: only now you see whether it is really a plan, or only a photo of one house.

## What you hand in

```text
infrastructure/
  test/                  the second environment: main.tf, variables, outputs
  modules/YOUR-MODULE/   one module of your own, with at least two tests
  plan.txt               the plan of both environments, before you built
  proof.md               six measurements, each with command and output
  decisions.md           four decisions (template from Module 7)
  cost.md                one page for Daniel, from the template
  cleanup.md             what was left over, and why
```

## The steps

**1. What may be different?** Make a list before you write a line: size, second copy, protection, alarms, sleeping hours, domain. Everything that is not on the list must be the same. Why?

**2. Build `test/`.** From the modules that are there. Another name, other addresses (so that both could be connected), its own state. If you have to copy a block, ask whether it should be a module.

**3. It sleeps.** Test runs on working days from 9:00 to 19:00, Indian time. Everything that can sleep, sleeps, also the database. Look at EventBridge Scheduler. Careful: a stopped RDS database starts again by itself after seven days.

**4. A module of your own.** Something that Meridian needs. Ideas:

- **maintenance page:** a page in S3 that CloudFront shows when the server is away
- **access log:** who visited what, kept for 90 days, and one question answered with Athena
- **nightly copy** of the notes of the agent and of the copilot into S3 (you saw in lab 11.5 that they are lost)

With tests that fail when they should.

**5. The same release, two places.** A release goes to test first. Only if it was healthy there, live may have it. Change the workflow so that it cannot be skipped.

**6. The mix-up.** What stops somebody from typing `destroy` in the wrong folder at 23:00? Build at least two walls. Then ask a friend to try.

**7. The proof.**

| Claim | How do you prove it? |
|---|---|
| Nobody reaches the database from outside | a command from outside, and a test |
| The server is replaceable | time from `-replace` to the first good answer |
| We can go back | time, and the errors during it |
| No secret in the state | search for it |
| Test costs a tenth | the bill after three days, by label |
| Everything is gone afterwards | `leftovers.py` |

**8. Ten minutes with Daniel.** With `cost.md`. And one question that you answer with "I do not know, I will tell you on Thursday".

You can do steps 1, 2, 4 and 6 completely in the pretend AWS (`rehearse.py`). For the proof, one afternoon in your real account is enough: about one dollar.

<details>
<summary>What Harish asks</summary>

- "What if somebody uses the live database from the test place?" (Different network, different passwords, different rights. Show all three.)
- "Do the test data contain real customers?" (They must not. Where do they come from?)
- "Who may type `apply`?"
- "You are ill for two weeks. What can the others do?"

</details>

## How your work is judged

0 = missing, 1 = there, 2 = good. **12 of 16** is a good result, **14** is ready for an interview.

| Criterion | 2 points means |
|---|---|
| Two places | Same modules, differences only from your list, separate state and addresses |
| Doors | Everything closed except the front entrance, proved by tests |
| Secrets | None in files, state, plan, or GitHub |
| Own module | Small, named well, with tests that you saw failing |
| Release | First test, then live, with an approval and a measured way back |
| Walls | Two different protections against the mix-up, tried by somebody else |
| Money | A number per order, sources, one recommendation, a measured bill |
| Clean up | Nothing left, or an explanation for each thing |

## If you want more

- **Your own name.** A domain, a certificate, `ops.` and `test.`
- **Mumbai.** Build `test` in ap-south-1. What was tied to Virginia without your knowing it?
- **Close the gap** between CloudFront and the server, in one of the three ways from lesson 11.6.
- **The robot plans.** A role that may only read, and not even secrets, writes the plan into the pull request.
- **OpenTofu** is a free sister of Terraform. Try `tofu plan` with the first steps. What is the same, what is different, and why are there two?

## What is in this folder

| | |
|---|---|
| `first-steps/` | The smallest useful project: 65 lines |
| `bootstrap/` | The bucket for the state |
| `modules/` | Nine modules, each with one job, four of them with tests |
| `live/` | The live environment, on one page |
| `release.sh`, `k8s/` | Bring out a release, go back, list |
| `check.sh`, `rehearse.py` | Check everything, build everything, without an account |
| `ci/` | Two workflows for GitHub Actions, to copy |
| `cost/` | The cost model, and the program that makes it |
| `eks-sprint/` | The same on Amazon EKS, optional |
| `tests/` | Tests of the release script and the cost model |

```bash
pip install -r requirements.txt
./check.sh
python -m pytest -q tests
```

Next: [the quiz](../quiz.md), then [Module 12](../../12-reliability-ha-dr/README.md).
