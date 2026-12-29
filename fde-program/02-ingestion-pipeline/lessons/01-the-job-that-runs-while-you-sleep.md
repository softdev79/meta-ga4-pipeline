# Lesson 2.1: The job that runs while you sleep

*Reading: 11 minutes. You need: Module 1 and its database.*

Since your first week, Meridian has a small Python script. Every night at two it writes a list of open orders for Arjun. On Tuesday, his people packed forty orders that were already cancelled.

The list was from Sunday.

You look into it. On Sunday night, the script came to order 7,214. The date in it was `31/02/2026`. There is no 31 February. Python stopped with an error, and the error was written into a window that nobody has open at two in the morning. The file from Sunday was still there. It looked like any other file.

One typing mistake, three different problems:

1. One bad row stopped 11,999 good ones.
2. Nobody was told.
3. Old data looked like new data.

A script that works when you watch it is a good start. This module is about the other kind: **a program that works when nobody watches**.

## Four promises

A program for the night has to promise four things. Every lesson of this module is about one of them.

| Promise | It means | Lesson |
|---|---|---|
| **It forgets nothing and guesses nothing** | A bad record is parked with its reasons. It never disappears, and nobody repairs it in silence | 2.4, 2.5 |
| **You can start it again at any time** | After a crash, after a power cut, twice in a row. The result is the same | 2.6 |
| **It gives up only when it must** | A short network problem is not a reason to wake somebody up. A wrong password is | 2.7 |
| **It speaks** | It says what it did, and somebody notices when it says nothing | 2.7, 2.9 |

## The night shift in one picture

![Read, check, load, park, move the bookmark](../images/pipeline.png)

People call this a **pipeline**, or **ETL**: *extract, transform, load*. Data flows in on one side, gets checked and cleaned, and comes out on the other side.

Follow one order from left to right:

1. The program asks the old database for the next 500 rows. It uses the five safe views from Module 1 and nothing else.
2. It checks every row. Can I read the date? Does the customer exist? Does the total fit?
3. Good rows go into clean tables. Bad rows go into **quarantine**, together with every reason.
4. It moves a **bookmark**: "I have seen everything up to number 6,820." Tomorrow it starts behind the bookmark, so it reads only what is new.
5. A copy goes to the cloud as a file. There, somebody else counts again.

The program lives inside Meridian's network, on a small machine in Harish's server room. It talks to the outside, and nobody talks to it from the outside. That was the deal in Module 1.

## See it run

If you did Module 1, you have the old database already. Otherwise build it first. It takes five seconds:

```bash
cd fde-program
python 01-fde-launchpad/project/legacy-db/make_legacy.py
cd 02-ingestion-pipeline/project
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

On Windows without WSL the last word of the second-last line is `.venv\Scripts\activate`. Then start the night:

```bash
python -m meridian_ingest run
```

```text
entity     read   loaded  quarantined
---------  -----  ------  -----------
customers  2020   2020    0
products   300    300     0
stock      900    900     0
orders     12000  11762   238
```

It needs less than two seconds. 238 orders are broken, exactly the 238 that you counted by hand in Module 1. This time nothing stopped.

Now do what no careful person does. Start it again:

```bash
python -m meridian_ingest run
```

```text
Nothing new since the last run.
```

Nothing came twice, nothing broke. That is the second promise, and it is the reason why you can sleep.

## Every night, every hour, every second?

Beginners like to ask: "Should this not be real-time?" Ask Arjun instead. His first truck leaves at eleven. A list that is fresh at eight o'clock is exactly as good as one from this second.

| How fresh? | How | What it costs you |
|---|---|---|
| Once a night | One start at 02:00 | Simple. If it fails, there is time to repair it before breakfast |
| Every 15 minutes | The same program, started 96 times a day | Still simple, because each run reads only what is new |
| Within a second | The old system must tell us about each change | New parts in a system that nobody may touch |

Always choose the slowest one that solves the problem. We take the night, and if Arjun asks for more, we change one line in the timetable.

## What goes wrong

- **"It worked on my laptop."** On your laptop somebody was looking. Ask of every step: and if this fails at three in the morning, who will know?
- **Everything new, every night.** The simplest pipeline deletes all and loads all again. With 12,000 orders this is fine. With 20,000 new orders a day it takes longer every week, until one morning it is not finished when people come to work.
- **The bookmark is a date.** "Give me everything since yesterday" sounds good, until a clock is wrong or an order gets changed later. Lesson 2.6 shows what to use.

## Remember

- A night program makes four promises: forget nothing, start again at any time, give up only when needed, speak.
- Read, check, load the good, park the bad, move the bookmark.
- Fresh enough is enough.

## Check yourself

**1. The script of Sunday had one bug. Why were there three problems?**

<details>
<summary>Answer</summary>

The bug was the crash at a bad date. The other two are missing promises: no message reached a person, and the old file stayed in its place without a sign that it was old. With those two repaired, Arjun would have known on Monday at eight.

</details>

**2. Why does the second run say "Nothing new"?**

<details>
<summary>Answer</summary>

The first run saved a bookmark for each table. The second run asks only for rows behind the bookmark, and there are none.

</details>

**3. Priya wants the list "live". What do you ask first?**

<details>
<summary>Answer</summary>

"Which decision do you make with it, and when?" If the answer is "at eight, before the trucks", then a list from the night is fresh enough. If somebody really decides every few minutes, start the same program every few minutes.

</details>

Next: [Lesson 2.2, A project that others can run](02-a-project-that-others-can-run.md)
