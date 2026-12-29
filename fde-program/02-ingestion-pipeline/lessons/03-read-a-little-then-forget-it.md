# Lesson 2.3: Read a little, then forget it

*Reading: 12 minutes. You need: lesson 2.2.*

Harish asks: "Your program runs on my smallest machine, with one gigabyte of memory. Will that be enough?"

Today there are 12,000 orders in the test copy. In the real system there are eleven million, back to 2014. If your program first reads everything into a list and then starts to work, the answer is no. And you find it out in the first real night.

## Not a truck, but your hands

![A list needs memory for everything, a stream only for one batch](../images/stream.png)

This is how most people begin:

```python
rows = cursor.fetchall()          # everything, now
for row in rows:
    work(row)
```

And this is a **generator**:

```python
def stream(self, entity, after=0, size=500):
    while rows := self.batch(entity, after, size):
        yield rows
        after = rows[-1]["ROW_VER"]
```

The word `yield` makes the difference. `return` gives something back and ends the function. `yield` gives something back and **waits**. The function stands still in the middle of its loop until somebody asks for the next batch. Then it goes on exactly there.

For the user it looks like a normal loop:

```python
for rows in source.stream("orders"):
    check_and_save(rows)          # the batch before this one is already forgotten
```

(`:=` means "assign and check at the same time": get the next batch, and stop when it is empty.)

Measure it yourself:

```bash
python tools/measure.py memory
```

```text
everything in one list:   19.6 MB
as a stream:               1.7 MB
```

With ten times more orders, the first number becomes ten times bigger. The second one stays. So you can answer Harish: "Yes. Today, and with eleven million rows."

## How do you ask for the next 500?

Nearly every tutorial shows this:

```sql
SELECT * FROM v_order ORDER BY ORD_NO LIMIT 500 OFFSET 5000
```

"Skip 5,000 rows, then give me 500." It works. But how does a database skip 5,000 rows? It reads them, and throws them away. For page 999 it reads nearly a million rows and gives you a thousand.

![Every page with OFFSET costs more than the one before](../images/pages.png)

Ten milliseconds do not sound bad. But every page is a little slower than the last, and there are eleven thousand pages.

There is a second problem, and it is worse. While you read, people work. Somebody deletes one order on page 3. Now everything moves up by one, and the first row of page 4 becomes the last row of page 3, which you have already read. **You never see it.** No error, no message, one order less.

## A bookmark instead of a page number

When you read a book, you do not count the pages from the beginning each evening. You put in a bookmark.

```sql
SELECT TOP (500) * FROM fde.v_order
WHERE ROW_VER > 6820
ORDER BY ROW_VER
```

`ROW_VER` is a number that the old system gives to every change. It only goes up. The last number of this batch is the start of the next one. With an index on this column, the database jumps directly to the place, on page 1 and on page 999. The technique is called **keyset pagination**.

Rows that move are no problem either. There are no pages that could shift, only "everything behind this number".

## How big is a batch?

![A batch of one is slow, more than a few hundred brings nothing](../images/batches.png)

Every batch ends with one transaction: the database writes everything to the disk and waits until it is really there. One record per batch means 15,220 times waiting. With 500 we wait 31 times. With 2,000 we wait 8 times, but it is not faster any more. The time is now in the work itself.

Why not take 10,000 then? Because a batch is also what you lose when something breaks, and what stays in memory. **Take the smallest number that is fast enough.** For us that is 500.

## The trap with the lines

An order has lines: two kettles, one towel. The simple way to get them:

```python
for order in rows:
    order["lines"] = query("SELECT ... WHERE ORD_NO = ?", order["ORD_NO"])
```

For 500 orders this asks the database 501 times. Each question travels through the network, and each travel takes maybe 2 milliseconds. That is one second per batch, only for travelling. This mistake is so common that it has a name: **N+1 queries**.

Ask once for the whole batch, and sort the answers in Python:

```python
lines = {row["ORD_NO"]: [] for row in rows}
for line in self._lines(list(lines)):        # WHERE ORD_NO IN (500 numbers)
    lines[line["ORD_NO"]].append(line)
```

Two questions instead of 501. You meet this trap again in Module 3, in Module 4 and in every job interview.

## Try it

```bash
python tools/measure.py pages
python tools/measure.py batches
python -m meridian_ingest --log-level INFO run      # with a fresh landing.db you see one line per batch
```

Your numbers will be different from ours. The shape of the curves will be the same.

## What goes wrong

- **`list(source.stream(...))`.** Somebody wanted to count the batches. Now everything is in memory again. Look for `list(`, `sorted(` and `len(` around generators.
- **A generator is empty the second time.** It goes in one direction only. If you need the data twice, ask for a new stream.
- **ORDER BY is missing.** Without it the database may hand out rows in any order. The bookmark then jumps over some.
- **The connection stays open for hours.** We ask in short questions, 500 rows each. Harish's database can breathe in between, and nobody in the shop is blocked.

## Remember

- `yield` hands over one batch and waits. The memory stays small, no matter how much comes.
- A bookmark beats `OFFSET`: always equally fast, and no row falls between two pages.
- Ask once per batch, never once per row.

## Check yourself

**1. What is the difference between `return` and `yield` in one sentence?**

<details>
<summary>Answer</summary>

`return` hands over a result and ends the function. `yield` hands over one piece, pauses, and goes on at the same place when the next piece is wanted.

</details>

**2. You read pages of 500 with `OFFSET`. While you read page 8, somebody deletes a row from page 2. What happens?**

<details>
<summary>Answer</summary>

All later rows move up by one. The first row of page 9 is now the last one of page 8, and you have already read page 8. You miss this row, and no error tells you.

</details>

**3. Why is 500 a good batch size and 1 is not? Why not 100,000?**

<details>
<summary>Answer</summary>

Each batch waits once for the disk. With 1 you wait 15,220 times. From a few hundred on, the waiting is so small that bigger batches bring nothing. But they need more memory, and after a crash you repeat more work.

</details>

Next: [Lesson 2.4, Never guess](04-never-guess.md)
