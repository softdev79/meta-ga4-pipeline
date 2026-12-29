![System design](images/cover.jpg)

# Module 7: The Scale Question

**Fifty times the traffic for one day, designed on paper, rehearsed on your laptop and defended in a meeting** · 5 weeks · about 50 hours · AWS cost: 0

"This year we do Black Friday together with the big brands," says Priya. "Marketing expects fifty times our normal traffic." Harish wants Kubernetes, Daniel a bigger database, and the person from the agency says "microservices". Nobody has asked a question yet.

You begin with an envelope and a pencil. Then you find out why 26 servers can become 2, what a crowd does to a cache, why a friendly "no" saves the day, and when you should **not** split a database. You prove it in a rehearsal, write it down, and defend it on Thursday at 15:00.

## After this module you can

- calculate a system before you draw it
- distribute work, and explain why the slow server is the normal case
- use caches without stampedes, and queues without endless lines
- say no early, and try again without causing a storm
- split data, move it while the shop is open, and say when you should not
- decide with the business what may be wrong for a moment
- prove a design at a tenth of its size
- write a design document and defend it in front of leadership

## Your plan

| Week | Read | Do |
|---|---|---|
| 1 | [7.1 The envelope](lessons/01-the-envelope.md) · [7.2 Many hands](lessons/02-many-hands.md) | [Lab 7.1: Numbers before boxes](labs/lab-7-1-numbers-before-boxes.md) |
| 2 | [7.3 Remember the answer](lessons/03-remember-the-answer.md) · [7.4 The waiting line](lessons/04-the-waiting-line.md) · [7.5 Say no, and say it early](lessons/05-say-no-early.md) | [Lab 7.2: Crowds](labs/lab-7-2-crowds.md) |
| 3 | [7.6 One database is not enough. Or is it?](lessons/06-one-database.md) · [7.7 What may be wrong for a moment?](lessons/07-what-may-be-wrong.md) | [Lab 7.3: Four drawers](labs/lab-7-3-four-drawers.md) |
| 4 | [7.8 The dress rehearsal](lessons/08-the-dress-rehearsal.md) · [7.9 Defend it](lessons/09-defend-it.md) | [Lab 7.4: The dress rehearsal](labs/lab-7-4-the-dress-rehearsal.md), [Lab 7.5: A wave on AWS](labs/lab-7-5-a-wave-on-aws.md) |
| 5 | [Quiz](quiz.md) | [Project: Thursday, 15:00](project/README.md) |

## What is in this folder

| | |
|---|---|
| [lessons/](lessons/) | Nine lessons of about eleven minutes |
| [labs/](labs/) | Five labs with every command and the result you should see |
| [project/](project/README.md) | The project of this module, eight simulations, the rehearsal and the tests |
| [templates/](templates/) | [Design document](templates/design-doc.md), [ADR](templates/adr.md), [review checklist](templates/review-checklist.md), [25 questions for the defence](templates/defence-questions.md), with a [finished design](templates/examples/design-doc-black-friday.md) and a [finished ADR](templates/examples/adr-no-sharding.md) |
| [quiz.md](quiz.md) | 20 questions with answers |
| [slides/](slides/) | A slide deck for teachers and for a quick look back |
| [handbook/](handbook/) | Everything as one PDF, to print or to read offline |

## What does it cost?

| Lab | AWS services | Free plan | Cost if you delete it the same day |
|---|---|---|---|
| 7.1 to 7.4 | none | | 0 |
| 7.5 | SQS, Lambda, DynamoDB, CloudWatch, SNS | yes | 0, inside the free amounts |

Next module: [Module 8, Enterprise AI architecture](../08-enterprise-ai-architecture/README.md)
