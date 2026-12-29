![Two lighthouses in a storm](images/cover.jpg)

# Module 12: Making It Bulletproof

**Reliability, high availability and disaster recovery** · 4 weeks · about 50 hours · AWS cost: about 1 USD, if you do the restore drill on the same afternoon as Module 11

"It must never go down," says Priya. Nothing on earth never goes down. But there is a difference between a shop that is dark for a day while everybody shouts, and a shop that is back after 40 minutes because it was practised in October.

In this module you cut the power, delete all orders, split a brain and switch off half of America. On your own computer, on a quiet afternoon, with a stopwatch. At the end Daniel can tell the board what happens on the worst day. And he can say when it was last tried.

## After this module you can

- turn "never" into a promise with numbers, prices and a signature
- say which setting loses confirmed orders, and which one makes the shop slow
- bring back deleted data while the shop stays open
- decide with the client what is switched off first
- run a game day, and learn something from it
- write an alarm that people believe, and a report without a guilty person

## Your plan

| Week | Read | Do |
|---|---|---|
| 1 | [12.1 What do you promise?](lessons/01-what-do-you-promise.md) · [12.2 Two of everything?](lessons/02-two-of-everything.md) · [12.3 Who takes over?](lessons/03-who-takes-over.md) | [Lab 12.1: A promise in numbers](labs/lab-12-1-a-promise-in-numbers.md), [Lab 12.2: The power goes out](labs/lab-12-2-the-power-goes-out.md) |
| 2 | [12.4 A copy is not a backup](lessons/04-a-copy-is-not-a-backup.md) · [12.5 Less, but not dark](lessons/05-less-but-not-dark.md) · [12.8 Break it yourself](lessons/08-break-it-yourself.md) | [Lab 12.3: Oops](labs/lab-12-3-oops.md), [Lab 12.4: The game day](labs/lab-12-4-the-game-day.md) |
| 3 | [12.6 When a whole region is gone](lessons/06-when-a-whole-region-is-gone.md) · [12.7 Alarms that people believe](lessons/07-alarms-that-people-believe.md) · [12.9 After the bad day](lessons/09-after-the-bad-day.md) | [Lab 12.5: Two regions](labs/lab-12-5-two-regions.md), [Lab 12.6: Beside, never over](labs/lab-12-6-beside-never-over.md) |
| 4 | [Quiz](quiz.md) | [Project: The worst day](project/README.md) |

## What is in this folder

| | |
|---|---|
| [lessons/](lessons/) | Nine lessons of about ten minutes |
| [labs/](labs/) | Six labs, four and a half of them without an account |
| [project/](project/README.md) | The project, the calculators, the replica lab, the game day, two regions, the restore drill, tests |
| [templates/](templates/) | [SLO sheet](templates/slo-sheet.md) ([example](templates/examples/slo-sheet-orders.md)), [plan for the worst day](templates/dr-plan.md), [game day report](templates/game-day-report.md) ([example](templates/examples/game-day-report-november.md)), [post-incident review](templates/post-incident-review.md) ([example](templates/examples/post-incident-review-payments.md)) |
| [quiz.md](quiz.md) | 20 questions with answers |
| [slides/](slides/) | A slide deck for teachers and for a quick look back |
| [handbook/](handbook/) | Everything as one PDF, to print or to read offline |

## What does it cost?

| Lab | AWS services | Free plan | Cost if you delete it the same day |
|---|---|---|---|
| 12.1 to 12.4 | none | | 0 |
| 12.5, second half | Lambda, DynamoDB, optional CloudFront | yes, from your credits | less than 0.01 USD |
| 12.6 | RDS, with the stack of Module 11 | yes, from your credits | about 0.05 USD, plus 0.12 USD per hour for Meridian |

The most important labs, 12.2, 12.3 and 12.4, run completely on your computer. You need Docker and about 6 GB of free memory.

Next module: [Module 13, Enterprise Sign-Off](../13-security-incident-response/README.md)
