# Lab 2.1: The first night

| | |
|---|---|
| **Time** | 60 minutes |
| **Cost** | 0. Everything runs on your computer |
| **You need** | Python 3.11 or newer. Lessons 2.1 to 2.5 |
| **You learn** | To run a pipeline, to read its report, and to see changes arrive |

You start the night shift for the first time. Then you play three days: a normal one, one with a repair, and one where nothing happens.

## Step 1: Build the old database and install the program

```bash
cd fde-program
python 01-fde-launchpad/project/legacy-db/make_legacy.py
cd 02-ingestion-pipeline/project
python -m venv .venv && source .venv/bin/activate      # Windows without WSL: .venv\Scripts\activate
pip install -e ".[dev]"
python -m pytest -q
```

```text
70 passed, 2 skipped in 6.69s
```

Always run the tests before you begin. If something is broken now, it was not you.

## Step 2: Run the night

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

And look at what is there now:

```bash
python -m meridian_ingest status
```

```text
table        rows
-----------  -----
customers    2000
products     300
stock        900
orders       11762
order_lines  25412
quarantine   238
```

**Question 1.** 2,020 customers were read and loaded, but there are only 2,000 rows. Where are the other twenty? Think first. The answer is at the end of this page.

The new database is a file, `landing.db`. Look into it with any SQLite program, or with:

```bash
python - <<'PY'
import sqlite3
for row in sqlite3.connect("landing.db").execute("SELECT status, COUNT(*) FROM orders GROUP BY 1 ORDER BY 2 DESC"):
    print(*row)
PY
```

Eight clean words, where there were twenty codes.

## Step 3: Look into quarantine

```bash
python -m meridian_ingest quarantine --limit 10
```

Choose one order from the list. Write down, in words for Bhiwandi and not for programmers: What is wrong with it? Who can decide what is right?

## Step 4: Somebody repairs an order

Among the ten you see `100167` with the date `31/02/2026`. Somebody in Bhiwandi looks at the paper and corrects it:

```bash
python tools/old_system.py repair 100167
python -m meridian_ingest run
```

```text
entity  read  loaded  quarantined
------  ----  ------  -----------
orders  1     1       0
```

**One** row was read, not 12,000. And quarantine? Now 237 are waiting. You did not delete anything. The record left by itself.

## Step 5: A normal day

```bash
python tools/old_system.py day
python -m meridian_ingest run
```

```text
300 orders were delivered today.
```

Compare the number of rows that were read with the number of changes. Then run it once more, without a change:

```text
Nothing new since the last run.
```

## Step 6: Is it right?

You should not believe a program because it prints nice tables. `verify` compares with a file that knows all planted mistakes:

```bash
python tools/old_system.py reset          # the old database, fresh, with all mistakes
rm landing.db*
python -m meridian_ingest run
python -m meridian_ingest verify
```

```text
PASS  every broken order was caught
PASS  no good order was rejected
PASS  loaded + quarantined = all orders
PASS  order totals agree with their lines
```

## You are finished when

- [ ] `verify` shows four times `PASS`
- [ ] you can explain why the second run reads nothing
- [ ] you have written a message to Bhiwandi about one broken order that they understand

## If something does not work

| What you see | What to do |
|---|---|
| `meridian_legacy.db not found` | Step 1, second line. The old database must be built first |
| `No module named meridian_ingest` | The virtual environment is not active, or `pip install -e` was forgotten |
| `verify` says FAIL after steps 4 and 5 | That is right! You changed the old database, and the truth file knows only the first state. Do step 6 from the beginning |
| `database is locked` | Another program has `landing.db` open, for example a database viewer. Close it |

## Clean up

```bash
rm landing.db*
```

**Answer to question 1.** The old system has 20 customers twice, as you saw in Module 1. Both rows have the same number. The second one updates the first one, and the newer one wins. That is the upsert from lesson 2.6.
