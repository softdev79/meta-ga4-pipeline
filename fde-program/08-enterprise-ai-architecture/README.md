![Enterprise AI architecture](images/cover.jpg)

# Module 8: Scaling the AI Layer

**One door for all models, new versions without fear, and answers to "Why not our own?"** · 4 weeks · about 40 hours · AWS cost: about 0

Daniel puts a bill on the table: "AI, 1,840 dollars. Who was that?" Nobody knows. On the same day the provider writes that the old model will be switched off in 60 days. And a friendly person with a slide says that their new one is 40 percent cheaper.

One AI feature is a project. Four of them are a **fleet**, and a fleet needs a harbour: one door, one exam, one bill. You build it, and you learn what goes on inside the big machines, so that you can say when an own one makes sense. (Mostly it does not.)

## After this module you can

- put one gateway in front of all models, with keys, limits and budgets
- keep going when a model is away
- let models take an exam, and explain why one exam is not enough
- release a new version to ten percent, and go back in a second
- save answers safely, and see why "nearly the same question" is dangerous
- calculate how large a model is, how fast it writes and how many people fit
- compare vector indexes, and keep the permissions inside the search
- watch a fleet: cost, quality, and changes that nobody announced

## Your plan

| Week | Read | Do |
|---|---|---|
| 1 | [8.1 One door](lessons/01-one-door.md) · [8.2 When the model is away](lessons/02-when-the-model-is-away.md) · [8.3 The exam](lessons/03-the-exam.md) | [Lab 8.1: The exchange](labs/lab-8-1-the-exchange.md), [Lab 8.2: The copilot goes through the door](labs/lab-8-2-the-copilot-goes-through.md) |
| 2 | [8.4 Ten percent first](lessons/04-ten-percent-first.md) · [8.5 The same question twice](lessons/05-the-same-question-twice.md) · [8.9 Watching the fleet](lessons/09-watching-the-fleet.md) | [Lab 8.3: A new version](labs/lab-8-3-a-new-version.md) |
| 3 | [8.6 Inside the machine](lessons/06-inside-the-machine.md) · [8.7 Rent or own?](lessons/07-rent-or-own.md) · [8.8 Fifty thousand neighbours](lessons/08-fifty-thousand-neighbours.md) | [Lab 8.4: Cards and neighbours](labs/lab-8-4-cards-and-neighbours.md), [Lab 8.5: The gateway on AWS](labs/lab-8-5-the-gateway-on-aws.md) |
| 4 | [Quiz](quiz.md) | [Project: "Who was that?"](project/README.md) |

## What is in this folder

| | |
|---|---|
| [lessons/](lessons/) | Nine lessons of about ten minutes |
| [labs/](labs/) | Five labs with every command and the result you should see |
| [project/](project/README.md) | The project, the gateway, the exam, the simulations and the tests |
| [templates/](templates/) | [AI register](templates/ai-register.md), [model card](templates/model-card.md), with a [filled one](templates/examples/model-card-mini-2.md) |
| [quiz.md](quiz.md) | 20 questions with answers |
| [slides/](slides/) | A slide deck for teachers and for a quick look back |
| [handbook/](handbook/) | Everything as one PDF, to print or to read offline |

## What does it cost?

| Lab | AWS services | Free plan | Cost if you delete it the same day |
|---|---|---|---|
| 8.1 to 8.4 | none | | 0 |
| 8.5 | Lambda, Parameter Store, DynamoDB, Scheduler, CloudWatch, SNS | yes | 0. With real models less than 0.05 USD |

The labs use pretend models, so that the numbers are the same for everybody and nothing costs money. The gateway, the vector search and the rollout are real. The graphics cards are calculated.

Next module: [Module 9, Linux, networking and shell](../09-linux-networking-shell/README.md)
