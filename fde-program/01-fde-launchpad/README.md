![The FDE Launchpad](images/cover.jpg)

# Module 1: The FDE Launchpad

**The role, SQL and the old data in the locked room** · 5 weeks · about 45 hours · AWS cost: less than 1 US cent

Priya cannot see her own orders. The data is in a server room, behind a firewall, on a system that has had no updates since 2024. The man with the key does not trust consultants any more.

This is your first week as a Forward Deployed Engineer. You do not write an app. You find out what is wrong, you learn to ask a database, and you get a key that opens exactly one door.

## After this module you can

- lead a first meeting and find the problem behind the wish
- write a site survey, a PRD-lite, a SOW and an ADR, one page each
- answer real questions with SQL: joins, groups, window functions
- read an old database that nobody explains, and count its mistakes
- reach private customer data in a way that an owner and a security officer accept

## Your plan

| Week | Read | Do |
|---|---|---|
| 1 | [1.1 What an FDE does](lessons/01-what-an-fde-does.md) · [1.2 Ask before you build](lessons/02-ask-before-you-build.md) | [Lab 1.1: Your first day](labs/lab-1-1-first-day.md) |
| 2 | [1.3 Four papers](lessons/03-four-papers.md) · [1.4 Ask one table](lessons/04-ask-one-table.md) | [Lab 1.2](labs/lab-1-2-sql-gym.md), questions 1 to 10 |
| 3 | [1.5 Bring tables together](lessons/05-bring-tables-together.md) · [1.6 Questions that sound hard](lessons/06-windows-and-indexes.md) | Lab 1.2, questions 11 to 32 |
| 4 | [1.7 Read an old database](lessons/07-read-an-old-database.md) · [1.8 A key that opens one door](lessons/08-a-key-that-opens-one-door.md) | Lab 1.2, questions 33 to 40 · [Lab 1.3: The smallest key](labs/lab-1-3-least-privilege.md) |
| 5 | [Quiz](quiz.md) | [Lab 1.4: No open door](labs/lab-1-4-no-open-door.md) on AWS · [Project: The first week](project/README.md) |

You have never written a program? Do the [two-week primer](../00-start-here/02-primer.md) first.

## What is in this folder

| | |
|---|---|
| [lessons/](lessons/) | Eight lessons of about ten minutes |
| [labs/](labs/) | Four labs with every command and the result you should see |
| [project/](project/README.md) | The project of this module, with a rubric, and all the code |
| [templates/](templates/) | Site survey, PRD-lite, SOW, ADR, and [finished examples](templates/examples/) |
| [quiz.md](quiz.md) | 20 questions with answers |
| [slides/](slides/) | A slide deck for teachers and for a quick look back |
| [handbook/](handbook/) | Everything as one PDF, to print or to read offline |

## What does it cost?

| Lab | AWS services | Free plan | Cost if you delete it the same day |
|---|---|---|---|
| 1.1, 1.2, 1.3 | none | | 0 |
| 1.4 | 1 x EC2 t3.micro, Session Manager | yes | about 0.01 USD from your credits |

Next module: [Module 2, The Ingestion Pipeline](../02-ingestion-pipeline/README.md)
