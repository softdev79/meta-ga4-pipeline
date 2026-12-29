# Lab 7.3: Four drawers

| | |
|---|---|
| **Time** | 75 minutes |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | Lesson 7.6 |
| **You learn** | To split data, and to move it while the shop is open |

## Step 1: The clock face

```bash
python -m scale ring
```

```text
method                       keys that move  fullest server, 1.0 = fair
hash % servers                          80%                        1.02
ring, 1 places per server               27%                        2.37
ring, 10 places per server              13%                        1.95
ring, 100 places per server             19%                        1.16
ring, 500 places per server             20%                        1.05
```

"13 percent is even better than 20!" says a colleague. Why is this wrong?

<details>
<summary>Answer</summary>

The new server should get a fifth of everything. If only 13 percent move, it got too little, and the old ones stay too full. You see it in the last column.

</details>

## Step 2: Real databases

```bash
python -m scale shards --keep build/shards
```

```text
20,000 orders in 4 databases: 4,995, 5,020, 5,024, 4,961
Order 413284878155661321 is in bucket 36, so in database 1. No search needed.
```

(Your order number is different, because the time is inside.) These are real SQLite files. Look inside:

```bash
ls -l build/shards
sqlite3 build/shards/orders-1.db "SELECT * FROM orders LIMIT 3"
sqlite3 build/shards/orders-1.db "SELECT bucket, COUNT(*) FROM orders GROUP BY bucket"
```

(No `sqlite3`? `python -m sqlite3 build/shards/orders-1.db "SELECT ..."` works from Python 3.12.)

## Step 3: Read a number

Take one order number from step 2 and take it apart:

```bash
python -c "n = 413284878155661321; print('bucket', n >> 12 & 1023, ' counter', n & 4095)"
```

Is it the bucket that stands in the row? Then open the console of your browser (F12) and type the number. What does JavaScript make of it? This is why our API must send it as text.

## Step 4: Move house while the shop is open

```text
Now 4 more databases, while the shop is open:
  moved 32 of 64 buckets, copied 9,843 orders, and 221 new orders came in meanwhile
  PASS  every order can still be found
  PASS  no order exists twice
  PASS  the newest 50 orders are right, merged from 8 databases
```

Read `move` in `scale/shards.py`. It has five steps. Now break it, in two rounds.

**Round 1.** Our databases are tiny, so everything happens within a blink. Give the customers a little more time: directly before the line `check = "SELECT COUNT(*)...` add

```python
        time.sleep(0.2)
```

Run it. It takes longer, and everything still says PASS. Now switch off the double writing: replace the line of step 1, `self.also[bucket] = to`, with `pass`, and the line `del self.also[bucket]` as well. Run it again:

```text
RuntimeError: bucket 32: the copy is different, we keep the old one
```

(Some more error lines follow, because our small shop goes down with it.) Orders came in after the copying, and they are only in the old place. Step 3 has compared both sides and refused to go on.

**Round 2.** Now you are in a hurry, and you leave out the comparison: replace the `raise RuntimeError(...)` line with `pass`.

```text
  moved 32 of 64 buckets, copied 12,079 orders, and 9,353 new orders came in meanwhile
  FAIL  every order can still be found
  FAIL  no order exists twice
  FAIL  the newest 50 orders are right, merged from 8 databases
```

Orders are gone, and no error was raised. Which step would you defend in a discussion, if somebody says "We do not need both"?

<details>
<summary>Answer</summary>

Both. Double writing prevents the damage, the comparison notices it when something else goes wrong. And without the pause of 0.2 seconds, all of it says PASS, although the code is broken. Such mistakes do not show on your laptop. They show on the day with many customers.

</details>

`git checkout scale/shards.py`

## Step 5: Which key?

Choose a shard key for each, and write down one question that becomes easy and one that becomes hard:

1. messages in a chat app
2. temperatures of 10,000 cool boxes, one value each minute
3. the stock of Meridian
4. all invoices of an accounting service with 500 companies, one of which has half of the invoices

## You are finished when

- [ ] you have found an order's database only by looking at its number
- [ ] you have lost orders on purpose, and know which two steps prevent it
- [ ] you have four keys with an easy and a hard question

## If something does not work

| What you see | What to do |
|---|---|
| In step 4 everything says PASS although you broke it | The pause of 0.2 seconds is missing, or it stands after the comparison |
| `no such table` | You looked into a file of an older run. Run step 2 again |

## Clean up

`rm -r build/shards`

Next: [Lab 7.4, The dress rehearsal](lab-7-4-the-dress-rehearsal.md)
