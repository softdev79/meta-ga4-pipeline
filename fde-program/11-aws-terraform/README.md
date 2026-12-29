![Building from a plan in the clouds](images/cover.jpg)

# Module 11: Going Live

**AWS with Terraform: a house that you can build again** · 9 weeks · about 90 hours · AWS cost: about 0.12 USD per hour on two or three afternoons

Eleven servers, clicked together by somebody who left in March. One is called `test-new-FINAL`. "I do not switch anything off," says Harish, "because I do not know what is connected to what."

You start again on a clean piece of land, and this time you write the plan down. At the end Meridian runs on AWS, with its own network, a database with a caretaker, an address with a lock in front of it, and a robot that brings out releases without a single key. And Daniel, the CTO, knows what it costs.

## After this module you can

- describe a whole environment in text, build it, change it, and take it away again
- keep the state and all secrets safe
- draw and prove a network in which nobody reaches the database
- throw away a server without losing an order
- release with a commit and an approval, and go back in seconds
- answer "what does it cost?" with a number per order and a recommendation
- say when a client needs EKS, and when not

## Your plan

| Week | Read | Do |
|---|---|---|
| 1 | [11.1 A plan you can read](lessons/01-a-plan-you-can-read.md) · [11.2 The notebook](lessons/02-the-notebook.md) | [Lab 11.1: Your first plan](labs/lab-11-1-your-first-plan.md) |
| 2 | [11.3 A piece of land](lessons/03-a-piece-of-land.md) · [11.4 Things we must not lose](lessons/04-things-we-must-not-lose.md) | [Lab 11.2: Only pretended](labs/lab-11-2-only-pretended.md) |
| 3 | [11.5 A server you may throw away](lessons/05-a-server-you-may-throw-away.md) · [11.6 The address the world sees](lessons/06-the-address-the-world-sees.md) | [Lab 11.3: A safe place](labs/lab-11-3-a-safe-place.md) |
| 4 | [11.8 Forward and back](lessons/08-forward-and-back.md) | [Lab 11.4: Meridian goes live](labs/lab-11-4-meridian-goes-live.md), [Lab 11.5: Back and forth](labs/lab-11-5-back-and-forth.md) |
| 5 | [11.7 A robot with a letter](lessons/07-a-robot-with-a-letter.md) | [Lab 11.6: The robot](labs/lab-11-6-the-robot.md) |
| 6 | [11.9 What does it cost?](lessons/09-what-does-it-cost.md) · [11.10 The big one](lessons/10-the-big-one.md) | [Lab 11.7: Ten minutes with the CTO](labs/lab-11-7-ten-minutes-with-the-cto.md), optional [Lab 11.8: EKS](labs/lab-11-8-the-eks-sprint.md) |
| 7 to 9 | [Quiz](quiz.md) | [Project: The second place](project/README.md) |

## What is in this folder

| | |
|---|---|
| [lessons/](lessons/) | Ten lessons of about ten minutes |
| [labs/](labs/) | Eight labs, two of them completely without an account |
| [project/](project/README.md) | The project, all Terraform files, the release script, workflows, tests |
| [project/cost/](project/cost/) | The cost model as an Excel file |
| [templates/](templates/) | [Cost conversation](templates/cost-conversation.md) with [an example](templates/examples/cost-conversation-black-friday.md), [infrastructure review](templates/infrastructure-review.md) |
| [quiz.md](quiz.md) | 20 questions with answers |
| [slides/](slides/) | A slide deck for teachers and for a quick look back |
| [handbook/](handbook/) | Everything as one PDF, to print or to read offline |

## What does it cost?

| Lab | AWS services | Free plan | Cost if you delete it the same day |
|---|---|---|---|
| 11.1, 11.2, 11.7 | none, a pretend AWS on your computer | | 0 |
| 11.3 | S3, Parameter Store | yes | 0 |
| 11.4 to 11.6 | EC2, RDS, ECR, CloudFront, and more | yes, from your credits | about 0.12 USD per hour. Plan 2 USD for all three |
| 11.8, optional | EKS | **not part of the free offers**, perhaps refused | about 0.20 USD per hour |

If you want to spend nothing at all: labs 11.1, 11.2 and 11.7 and most of the project work with the pretend AWS. You then miss only the real afternoon, and it is worth its dollar.

**Every AWS lab ends with a "Clean up".** Do it on the same day. The database costs money also when the server sleeps.

Next module: [Module 12, Making It Bulletproof](../12-reliability-ha-dr/README.md)
