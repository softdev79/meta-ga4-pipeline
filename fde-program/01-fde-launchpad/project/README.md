# Project 1: The first week at Meridian

*Time: 12 to 16 hours. Cost: 0. Do the four labs first.*

It is Friday of your first week. At three o'clock you sit in a room with Priya, Harish, Meera and Daniel. They have forty minutes. After that they decide if you may go on.

You bring one folder. This project is that folder.

## What you hand in

Make a repository of your own, for example `meridian-week-1`, with this content:

```text
meridian-week-1/
  README.md                       one page: what is in here, and what do you recommend?
  docs/site-survey.md             what is here?
  docs/prd-lite.md                which problem do we solve?
  docs/sow.md                     who does what until when?
  docs/adr/001-way-to-the-data.md how does the data get out of the locked room?
  docs/adr/002-....md             one more decision of your own
  sql/data-quality.sql            the queries that find the broken orders
  sql/late-orders.sql             the ten lines that Arjun needs at eight in the morning
  access/proof.txt                the output of apply_access.py
```

The templates are in [templates/](../templates/). A finished example of each paper is in [templates/examples/](../templates/examples/). Write yours first.

## The steps

**1. Discovery.** Play [lab 1.1](../labs/lab-1-1-first-day.md) and write the site survey. Every number in it needs a source: a person or a query.

**2. Look into the data.** The database is `build/meridian_legacy.db`. Write one query for each kind of mistake, and add up how many orders have at least one of them. Your number should be **238**. If it is not, find out why before you read on. Two hints: one order can have several broken lines but counts once, and prices are texts. A way to do it is in [solution/data-quality.sql](solution/data-quality.sql), for afterwards.

**3. The list for Arjun.** He said: "I need to know which orders will be late today, and I need it before eleven. Ten lines are enough." Write this query on the clean database. You have to decide what "late" means. Write your definition as a comment above the query, in words that Arjun understands. Ours is in [solution/late-orders.sql](solution/late-orders.sql), and it is not the only right one.

**4. The way to the data.** Do [lab 1.3](../labs/lab-1-3-least-privilege.md) and keep the output as a proof. Write ADR-001 with at least three different ways and with a disadvantage of your own choice.

**5. The offer.** PRD-lite and SOW, one page each. Write down what is *not* included.

**6. Friday, three o'clock.** Record yourself with your phone: five minutes, no slides, only your one-page README on the table. Then watch it. Would Priya understand every sentence?

## How it is judged

| | 0 points | 1 point | 2 points |
|---|---|---|---|
| **Problem** | A wish ("they want a screen") | A problem, but without a number | Who, what, how often, how much, why |
| **Sources** | Claims without a source | Some numbers have a source | Every number has a person or a query behind it |
| **Data** | Mistakes are mentioned | Queries find most of them | 238 found, each kind has an owner and a next step |
| **Late orders** | The query runs | It has a clear definition of "late" | Arjun could work with it tomorrow, ten lines, the most urgent first |
| **Access** | "We need a login" | Views and a login of its own | Proof with allowed and blocked, and a plan for a stolen password |
| **Decision** | Only one way | Several ways | Several ways, with the disadvantages of the chosen one |
| **Limits** | Nothing is excluded | A list of what is not included | The same, and what Meridian must deliver until which day |
| **Language** | Only engineers understand it | Mostly simple | Priya understands page one, Harish finds his answers on page two |

12 of 16 points are good. With 14 you can show it in an interview.

## Compare

When you are finished, read `python -m fdelab teach meridian-legacy` in the folder `fde-lab`, and the solutions of the gym for questions 33 to 40. Then change your papers. In real life you also write them twice.

## What is in this folder

| Folder | What it is |
|---|---|
| `sql-gym/` | 40 questions with a checker |
| `core-schema/` | The clean database that every later module uses |
| `legacy-db/` | The old database with planted mistakes, for SQLite and for a real SQL Server |
| `solution/` | Our queries for steps 2 and 3. Look at them when yours are finished |
| `secure-access/` | The rules for the login, the test that tries to break them, and the AWS lab |
| `tests/` | Checks that all of this works: `python -m pytest tests` |

Next: [Module 2, The Ingestion Pipeline](../../02-ingestion-pipeline/README.md). There you build the small program that lives in Harish's network.
