# Lab 12.1: A promise in numbers

| | |
|---|---|
| **Time** | 90 minutes |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | Python 3.11 or newer, lessons 12.1, 12.5 and 12.7 |
| **You learn** | To turn "it must never go down" into a table that a client can sign |

Five small calculators answer the question "how reliable is that?". They need no installation.

```bash
cd fde-program/12-reliability-ha-dr/project
python -m sums chain
```

## Step 1: The chain

```text
our shop                                                     works  away per year
---------------------------------------------------------  -------  -------------
one server, one database, we wait for the payment partner  98.397%       5.9 days
two servers                                                99.381%       54 hours
two servers, database with a second copy                   99.480%       46 hours
... and we do not wait for the partner (queue, later)      99.980%    106 minutes
```

Now open `sums/__main__.py` and find the function `chain`. Change the number of the partner to 99.9%. Is the queue still worth it? Then put it back.

Add a line of your own: *three* servers, no second database. Did the third one help? Why so little?

## Step 2: The budget

```bash
python -m sums budget
python -m sums budget --slo 99.5
python -m sums budget --slo 99.99
```

Fill in:

| Promise | How long may everything be dead in a month? | Who can react in this time? |
|---|---|---|
| 99.5% | | |
| 99.9% | | |
| 99.99% | | |

## Step 3: Alarms

```bash
python -m sums alarms
```

Four rules, one month, three real troubles (lesson 12.7). Now you are the author of a fifth one. In the function `alarms`, add a line to `rules`, for example "5 bad minutes within the last 15". Your goal: 0 calls for nothing, and all three troubles seen within 15 minutes.

Did you manage it? Then change the `seed` in `month` from 7 to 8 and look again. **A rule that is good only for one month has learned the month by heart.**

## Step 4: Who gets an answer?

```bash
python -m sums overload
python -m sums cells
```

In `KINDS` you find five kinds of visits and their importance. Is "look at products" really less important than "look at an order"? Give your own order and write one sentence for Priya to defend it.

## Step 5: The table for Daniel

Take the [SLO sheet](../templates/slo-sheet.md) and fill it in for *orders*, *copilot* and *dashboard for managers*. For each: the goal, how it is measured, how long away, how much lost, who said yes to it. One of the three must have a clearly weaker promise than the others. Defend that.

A [filled-in example](../templates/examples/slo-sheet-orders.md) is there. Look only after you have your own.

## You are finished when

- [ ] You can explain why the third server helps so little
- [ ] Your alarm rule has been tried on two different months
- [ ] The SLO sheet has three lines, and not all of them say 99.9%

## If something does not work

| What you see | What to do |
|---|---|
| `No module named sums` | You are in the wrong folder. It must be `12-reliability-ha-dr/project` |
| `invalid choice` | The names are `chain`, `budget`, `alarms`, `cells`, `overload` |

## Clean up

Nothing to do. `git diff sums` shows what you have changed. Keep your alarm rule if you like it.

Next: [Lab 12.2, The power goes out](lab-12-2-the-power-goes-out.md)
