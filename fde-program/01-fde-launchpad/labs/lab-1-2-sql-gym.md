# Lab 1.2: The SQL gym

| | |
|---|---|
| **Time** | 10 to 14 hours, in small pieces over two weeks |
| **Cost** | 0. Everything runs on your computer |
| **You need** | Python 3.11 or newer. No database, no installation |
| **You learn** | To answer real questions with SQL, from one table to window functions |

40 questions, and every one is something that a client really asks. Your answer is compared with the right one, so you know at once if it is correct.

## Step 1: Start

```bash
cd fde-program/01-fde-launchpad/project
python sql-gym/gym.py start
python sql-gym/gym.py show 1
```

```text
Question 1: Look at the products  (database: core)

Show the sku and name of every product in the 'Toys' category.

Write your answer in answers/01.sql, then run:  python gym.py check 1
```

## Step 2: Try things out first

Do not write the answer at once. Look at the table, play with it:

```bash
python sql-gym/gym.py tables
python sql-gym/gym.py sql "SELECT * FROM products LIMIT 3"
python sql-gym/gym.py sql "SELECT sku, name FROM products WHERE category = 'Toys' LIMIT 3"
```

When you like the result, save the query (without LIMIT, if the question wants all rows) in `sql-gym/answers/01.sql`.

## Step 3: Check

```bash
python sql-gym/gym.py check 1
```

You see either `PASS  Correct.` or, for example:

```text
NOT YET  You returned 3 row(s). The right answer has 66.
```

The message tells you what is different: the number of rows, the number of columns, or the first row that does not fit.

## Step 4: A plan that works

| Days | Questions | Read before |
|---|---|---|
| 1 to 3 | 1 to 10: one table | [Lesson 1.4](../lessons/04-ask-one-table.md) |
| 4 to 7 | 11 to 22: groups and joins | [Lesson 1.5](../lessons/05-bring-tables-together.md) |
| 8 to 11 | 23 to 32: steps and windows | [Lesson 1.6](../lessons/06-windows-and-indexes.md) |
| 12 to 14 | 33 to 40: the old database | [Lesson 1.7](../lessons/07-read-an-old-database.md) |

Four questions in an hour is a good speed at the beginning. When you are stuck for more than ten minutes, use `hint`. When you are stuck for 25 minutes, read `solution`, close it, and write the query again the next morning without looking. That is not cheating, that is how it stays in your head.

```bash
python sql-gym/gym.py hint 14
python sql-gym/gym.py solution 14
python sql-gym/gym.py progress
```

## You are finished when

- [ ] `progress` says `Solved 40 of 40.`, or at least 32 with all of level 4
- [ ] you can explain the fan-out trap (question 22) to somebody who does not know SQL
- [ ] you can write "newest row for each customer" without looking it up

## If something does not work

| What you see | What to do |
|---|---|
| `no such table` | Run `start` first. For the old database add `--legacy` to the `sql` command |
| `no such column: name` | Look at `tables`. In the old database the columns have short names in capital letters |
| Right numbers, but NOT YET | Read the question again: which columns, in which order, sorted how? |
| `attempt to write a readonly database` | `sql` only reads. You cannot break anything |

## Clean up

Nothing to do. Your answers stay on your computer, Git ignores the folder `answers/`. Do you want to show them? Put them into your own portfolio repository.
