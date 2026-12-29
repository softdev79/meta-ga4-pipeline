# Lab 2.3: The new scanner

| | |
|---|---|
| **Time** | 75 minutes |
| **Cost** | 0. Everything runs on your computer |
| **You need** | Lab 2.1, lessons 2.4, 2.5 and 2.8 |
| **You learn** | To react to a surprise from the customer: understand, test first, repair, bring back |

Wednesday, 08:10. A message from Harish's team: *"The night job ended with code 2. Is something broken?"*

## Step 1: The surprise

Play the night. First a clean start:

```bash
python tools/old_system.py reset
rm -f landing.db*
python -m meridian_ingest run
```

Then something happens in Bhiwandi, and the next night comes:

```bash
python tools/old_system.py scanner
python -m meridian_ingest run
```

```text
The new scanner in Bhiwandi has touched 250 orders.
STOPPED: 100.0% of 250 records are bad (limit 5.0%)
Nothing is lost. Look at `python -m meridian_ingest quarantine`, talk to the data owner, then run again.
```

## Step 2: Understand before you repair

```bash
python -m meridian_ingest quarantine --limit 500 | grep "'2026\." | head -3
python -m meridian_ingest quarantine
```

```text
problem                     times
--------------------------  -----
bad date                    279
...
```

Yesterday there were 29 bad dates, today 279. Find three examples of the new style. What do they have in common?

Now stop. Before you change anything, write down three questions for Arjun. For example: is the first number after the year the month or the day? How long will the old scanners still be used? Who can tell us next time, before it happens?

(Arjun answers: "Year, month, day. Bhiwandi only. The other two warehouses get theirs in March. Sorry, I did not know that you need to know that.")

## Step 3: First a test, and it must be red

Open `tests/test_normalise.py`. Find the list with the four date styles, and add a line for the new one:

```python
    ("2026.11.20 14:05", datetime(2026, 11, 20, 14, 5)),
```

```bash
python -m pytest tests/test_normalise.py -q
```

```text
FAILED tests/test_normalise.py::test_all_four_legacy_date_styles[2026.11.20 14:05-expected5] - ValueError: unreadable date '2026.11.20 14:05'
```

Red, and for the right reason. Now you know that your test really tests the problem.

## Step 4: Repair

In `src/meridian_ingest/normalise.py`, add the new pattern to `DATE_FORMATS`. Which pattern? Year with four digits is `%Y`, month `%m`, day `%d`, hour `%H`, minute `%M`. The dots are simply dots.

```bash
python -m pytest -q
```

All green, also the old ones. And the test has a wrong name now: it says "four", but there are five. Change the name. Names that lie cost the next person an hour.

## Step 5: Bring them back

You are happy and start the pipeline:

```bash
python -m meridian_ingest run
```

```text
Nothing new since the last run.
```

**Question 1.** Why are the 250 orders not loaded? Answer it before you read on.

```bash
python -m meridian_ingest replay
```

```text
480 parked records checked again: 242 are good now, 238 stay parked.
```

**Question 2.** The scanner touched 250 orders, but only 242 came back. Where are the other eight?

## Step 6: Tell people

Write two short messages:

1. To Harish's team, who asked if something is broken. What happened, is something lost, do they need to do anything?
2. To Arjun. One sentence of thanks, and one small agreement for the next time.

A good message has the result in the first sentence: *"All orders from Bhiwandi are in the list again since 09:20. Nothing was lost."*

## Step 7: Put the change away properly

```bash
git add -A && git commit -m "Read the date style of the new scanner in Bhiwandi"
```

The message says **why**. *What* you changed, everybody can see in the change itself.

## You are finished when

- [ ] you saw your test red first and green afterwards
- [ ] `replay` brought 242 orders back
- [ ] both messages are written, and your grandmother would understand them

## If something does not work

| What you see | What to do |
|---|---|
| The test is green at once | You changed `normalise.py` already, or the new line is in the wrong list |
| `replay` says "0 are good now" | The pattern does not fit. Compare it with an example letter by letter: `2026.11.20 14:05` |
| `replay` says "0 parked records" | You started with an empty `landing.db`. Begin again with step 1 |

## Clean up

```bash
python tools/old_system.py reset
rm -f landing.db*
```

**Answer to question 1.** The bookmark has passed them. When the run stopped, the batch was already saved, with 250 records in quarantine and the bookmark behind them. That is why nothing was lost. But a normal run reads only new rows.

**Answer to question 2.** They were broken already before the scanner came. Six of them show two reasons at once:

```text
orders 111077: ORD_DT: unreadable date '2026.11.14 04:12'; lines.1.PROD_CD: product 'MR-OLD-9999' does not exist
```

That is why the program collects all reasons. The other two have a wrong total. This check needs readable numbers and dates, so it can speak only after the first problem is solved.
