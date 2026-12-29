# Lab 3.2: Sixty customers, twenty-five pans

| | |
|---|---|
| **Time** | 75 minutes |
| **Cost** | 0. Everything runs on your computer |
| **You need** | Lab 3.1, lesson 3.3, Docker |
| **You learn** | To build a race on purpose, to miss it with the wrong test, and to repair it |

You build the mistake from last year's Diwali sale into a good program. Then you see that your laptop hides it.

## Step 1: The right version

With the backend running:

```bash
python tools/loadtest.py --oversell
```

```text
Non-stick Pan Pro (MR-KIT-0058): 25 left in BLR. 60 customers press Buy at the same moment ...
Answers: {'out_of_stock': 35, 201: 25}. Available now: 0
PASS  never sold more than we had
```

## Step 2: Build the mistake

Open `app/services/stock.py`. In the function `reserve`, replace the block from `changed = ...` to `missing.append(sku)` by this:

```python
        shelf = session.get(Stock, (warehouse, sku))
        if shelf.on_hand - shelf.reserved >= wanted[sku]:            # look
            session.execute(update(Stock).where(Stock.warehouse == warehouse, Stock.sku == sku)
                            .values(reserved=shelf.reserved + wanted[sku]))      # then write
        else:
            missing.append(sku)
```

Read it. Would you have found the mistake in a review? Restart the server and test again:

```bash
python tools/loadtest.py --oversell
```

```text
PASS  never sold more than we had
```

**Question 1.** The code is wrong, and the test is green. How can that be?

## Step 3: The database of the real shop

Stop the server. Start PostgreSQL and use it:

```bash
docker run --name meridian-pg -e POSTGRES_PASSWORD=practice -p 127.0.0.1:5432:5432 -d postgres:17-alpine
export MERIDIAN_DATABASE_URL=postgresql+psycopg://postgres:practice@127.0.0.1:5432/postgres
python -m app.seed
uvicorn app.main:app
```

In the other window:

```bash
python tools/loadtest.py --oversell
```

```text
Answers: {201: 60}. Available now: 21
FAIL  the numbers do not add up
```

There it is. Sixty orders, twenty-five pans, and the shop believes that 21 are left.

**Question 2.** 60 were sold, but the number went down only by 4. Draw the way of two customers on paper and explain it.

## Step 4: Repair it

```bash
git checkout app/services/stock.py
```

Restart the server, test again. Now it must say `PASS`, with PostgreSQL too.

## Step 5: Opposite baskets

In `reserve`, change `for sku in sorted(wanted):` to `for sku in wanted:`. Then run the test that sends baskets in opposite order. Stop the server first.

> [!CAUTION]
> With `TEST_POSTGRES_URL` the tests **empty this database** before each test. Here it is only practice data. Never point it at a database that you need.

```bash
TEST_POSTGRES_URL=$MERIDIAN_DATABASE_URL python -m pytest tests/test_under_pressure.py -q
docker logs meridian-pg 2>&1 | grep "deadlock"
```

```text
FAILED tests/test_under_pressure.py::test_two_baskets_in_opposite_order_do_not_block_each_other
ERROR:  deadlock detected
```

PostgreSQL has thrown some orders out, and these customers got a 503. Put `sorted` back. All three tests are green again, and much faster. Then fill the shop again with `python -m app.seed`.

## Step 6: How fast is it?

```bash
python tools/loadtest.py
```

| | Ours (PostgreSQL) | Yours |
|---|---|---|
| Requests per second | 150 | |
| Place order, median | 240 ms | |
| Place order, p99 | 361 ms | |

Do the same with SQLite (`unset MERIDIAN_DATABASE_URL`, restart). What is better, what is worse?

## You are finished when

- [ ] you have seen `FAIL` and `PASS` for the same test
- [ ] you can explain question 2 with your drawing
- [ ] `git diff app` shows nothing

## If something does not work

| What you see | What to do |
|---|---|
| `port is already allocated` | Another PostgreSQL uses 5432. Take `-p 127.0.0.1:5433:5432` and 5433 in the address |
| `connection refused` | PostgreSQL needs a few seconds after `docker run` |
| Step 3 says `PASS` | Is the server using PostgreSQL? The variable must be set in the window **of the server**. And did you restart it after the change? |

## Clean up

```bash
docker rm -f meridian-pg
unset MERIDIAN_DATABASE_URL
```

**Answer to question 1.** SQLite lets only one writer in at a time. The 60 customers stand in line, so nobody overtakes. The mistake is there, but this database cannot show it.

**Answer to question 2.** Many customers read the same number, for example 0 reserved, and all write 1. Each covers the others. The orders exist, but the counter moved only once for the whole group.
