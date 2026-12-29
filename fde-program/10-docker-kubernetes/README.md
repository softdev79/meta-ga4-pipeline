![Containers in the harbour](images/cover.jpg)

# Module 10: Containerizing Meridian

**Docker and Kubernetes: from "works on my machine" to "works, whatever happens"** · 5 weeks · about 55 hours · AWS cost: about 0.10 USD per hour in one lab

You send Harish your backend. An hour later he is standing at your desk: wrong version of Python, missing packages, and now the report of the finance team is broken, too. "But it works on my machine." "Then let us send your machine to the customers," he says.

That is a joke. In this module you do exactly that. You pack all of Meridian into boxes, start them with one command, and then hand them to a helmsman who watches over them day and night.

## After this module you can

- build images that are small, safe and exactly the same tomorrow
- start a system of nine containers with one command, and watch it with Grafana
- explain Kubernetes with seven words, and say when a client does *not* need it
- release a new version without a single customer noticing, and prove it
- set memory, processors and automatic growth from measured numbers
- allow only the connections that have a reason
- release with a commit and undo it with a revert
- find the eight most common faults with three commands

## Your plan

| Week | Read | Do |
|---|---|---|
| 1 | [10.1 It works on my machine](lessons/01-it-works-on-my-machine.md) · [10.2 A small, safe box](lessons/02-a-small-safe-box.md) | [Lab 10.1: Your first box](labs/lab-10-1-your-first-box.md) |
| 2 | [10.3 Nine boxes, one command](lessons/03-nine-boxes-one-command.md) · [10.4 Say what you want](lessons/04-say-what-you-want.md) | [Lab 10.2: The whole house](labs/lab-10-2-the-whole-house.md) |
| 3 | [10.5 Two different questions](lessons/05-two-different-questions.md) · [10.6 How much is enough?](lessons/06-how-much-is-enough.md) · [10.7 Things that remember](lessons/07-things-that-remember.md) | [Lab 10.3: The helmsman](labs/lab-10-3-the-helmsman.md) |
| 4 | [10.8 Who may talk to whom?](lessons/08-who-may-talk-to-whom.md) · [10.10 Three commands](lessons/10-three-commands.md) | [Lab 10.4: Eight faults](labs/lab-10-4-eight-faults.md) |
| 5 | [10.9 Git is the truth](lessons/09-git-is-the-truth.md) · [Quiz](quiz.md) | [Lab 10.5: Nobody touches the cluster](labs/lab-10-5-nobody-touches-the-cluster.md), [Lab 10.6: The harbour on AWS](labs/lab-10-6-the-harbour-on-aws.md), [Project: One command](project/README.md) |

## What is in this folder

| | |
|---|---|
| [lessons/](lessons/) | Ten lessons of about ten minutes |
| [labs/](labs/) | Six labs with every command and the result you should see |
| [project/](project/README.md) | The project, all images, Compose, Kubernetes files, GitOps, eight faults, and the tests |
| [templates/](templates/) | [Image checklist](templates/image-checklist.md), [service card](templates/service-card.md) and [an example](templates/examples/service-card-label-printer.md) |
| [quiz.md](quiz.md) | 20 questions with answers |
| [slides/](slides/) | A slide deck for teachers and for a quick look back |
| [handbook/](handbook/) | Everything as one PDF, to print or to read offline |

## What does it cost?

| Lab | AWS services | Free plan | Cost if you delete it the same day |
|---|---|---|---|
| 10.1 to 10.5 | none, everything on your computer | | 0 |
| 10.6 | EC2 m7i-flex.large, 24 GB disk | yes, from your credits | about 0.10 USD per hour |

Your computer needs 8 GB of memory, better 16. If it has less, do labs 10.2 to 10.5 on the [workbench](../00-start-here/04-workbench.md) or on the server of lab 10.6.

Next module: [Module 11, AWS with Terraform](../11-aws-terraform/README.md)
