# Lesson 1.7: Read a database that nobody explains

*Reading: 12 minutes. You need: lesson 1.6.*

"The data is clean," says Harish. "We have checks in the program since 2016."

He is not lying. The program checks. But the program is not the only door. There was an import from another shop in 2018. There is a script that a colleague runs at the end of the month. And in Bhiwandi the scanner is broken, so people type the date.

Nobody will tell you this. The data will.

## First look: names, sizes, samples

```bash
python sql-gym/gym.py tables
python sql-gym/gym.py sql --legacy "SELECT ORD_NO, ORD_DT, ORD_STAT, TOT_AMT FROM ORD_HDR LIMIT 5"
```

```text
ORD_NO  ORD_DT               ORD_STAT   TOT_AMT
------  -------------------  ---------  ---------
100020  2026-08-23 02:18:33  DLV        ₹7,818.30
100009  2026-08-22 23:54:24  DLV        2756.00
100040  23-AUG-2026 05:24    DLV         696.00
100065  2026-08-23 09:30:35  DELIVERED  18571.36
100002  2026-08-22 23:17:58  D          ₹8,797.99
```

Five rows, and you already know a lot. `ORD_HDR` is the order header, `_MST` will be a master table, `_DTL` the details. The date is a text and comes in two styles. The money is a text too, sometimes with a sign, sometimes with a space in front. `DLV`, `DELIVERED` and `D` mean probably the same thing.

*Probably.* Write that word next to every guess until somebody has confirmed it.

## Six questions for every table

| Question | How you ask it |
|---|---|
| How many rows? | `COUNT(*)` |
| What is one row? Is the key really unique? | `GROUP BY key HAVING COUNT(*) > 1` |
| What is empty? | `COUNT(*) - COUNT(column)` |
| Which values exist? | `GROUP BY column ORDER BY COUNT(*) DESC` |
| What is the smallest and the biggest? | `MIN`, `MAX` |
| Who has no partner? | `LEFT JOIN ... WHERE ... IS NULL` |

This takes an hour for six tables. It is the best hour of the whole project. The fourth question gives this for the status:

```text
status     n
---------  ----
DELIVERED  3326
D          3326
DLV        3311
RTN        291
R          274
CANCELLED  255
```

There are 20 different ways to write eight states. One of them is `"New "` with a space at the end, seven times. If your program only knows `NEW`, these seven orders disappear.

## What we found

![238 of 12,000 old orders are broken](../images/dirty-orders.png)

That is two percent. It sounds like little. But two percent of 20,000 orders per day would be 400 angry customers every day.

- **98 totals** do not match their lines. Who is right, the header or the lines? Only Grace can say.
- **53 orders** belong to a customer who was deleted.
- **31 lines** have a quantity of zero or less. Perhaps somebody used it for a return.
- **29 dates** cannot be read: empty, `00/00/0000`, `31/02/2026`.
- **27 lines** name a product that does not exist.

And 20 customers are there twice, 45 have no e-mail address.

## Do not repair it in silence

You see `31/02/2026`. It was surely the 28th, or the 3rd of March? If you correct it, the report looks nice, and it is wrong, and nobody can find out any more.

Three rules:

1. **Count it.** "Two percent of the orders have a problem, here is the list."
2. **Ask the owner.** Each kind of mistake has a person who knows the answer.
3. **Put it aside, do not throw it away.** Broken rows go into a separate table with the reason. In Module 2 you build exactly that. It is called *quarantine*.

And be kind when you show the list. Not "Your data is bad", but "I found 238 orders that I do not understand. Can you help me with the first five?" People who feel attacked defend the data. People who are asked for help explain it.

## Which column tells me what is new?

Tomorrow you want only the new and changed rows, not all 12,000 again. You need a bookmark. There are two candidates:

- `LST_UPD_DT`, the time of the last change. It is a text in four styles, it goes backwards when somebody corrects the clock, and two rows can have the same one.
- `ROW_VER`, a number that the database itself gives to every change. It only goes up.

Take the number. Question 40 of the gym proves it to you with the data.

## Try it

Do questions 33 to 40 of the gym. All of them work on the old database, and each one is a detective job.

```bash
python sql-gym/gym.py show 33
```

## Remember

- "The data is clean" is a feeling. A count is a fact.
- Six questions for each table, one hour, before you plan anything.
- Count, ask, put aside. Never correct in silence.

## Check yourself

**1. You find the status codes `C`, `CXL` and `CANCELLED`. What do you do before you treat them as the same?**

<details>
<summary>Answer</summary>

You look at a few orders of each kind and ask the person who works with them. `C` could also mean "closed". Then you write the translation down in one table that everybody can read.

</details>

**2. Why is a date in a text column dangerous?**

<details>
<summary>Answer</summary>

The database accepts everything, also "tomorrow". It sorts by letters and not by time. And `03/04/2026` can be the 3rd of April or the 4th of March.

</details>

**3. The owner says "just delete the 238 orders". What do you answer?**

<details>
<summary>Answer</summary>

That you put them aside with a reason, and that nobody has to look at them. Deleting cannot be undone, and some of these orders were paid by a real customer.

</details>

Next: [Lesson 1.8, A key that opens only one door](08-a-key-that-opens-one-door.md)
