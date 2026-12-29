# Lab 7.2: Crowds

| | |
|---|---|
| **Time** | 90 minutes |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | Lessons 7.3, 7.4 and 7.5 |
| **You learn** | What crowds do to caches, queues and limits, and which small line helps |

For each step: **first guess, then run.** Write your guess down. It costs ten seconds and doubles what you learn.

## Step 1: The favourites

Guess: if the cache holds only 1 percent of the products, how many percent of the questions does it answer?

```bash
python -m scale cache
```

Read the first two tables. Then look at the third:

```text
protection              database queries in 30 s  most at the same time  visitors who waited  longest wait
no protection                                897                    316                  897        300 ms
single flight                                  3                      1                  897        300 ms
stale while revalidate                         3                      1                  296        300 ms
```

Why 3 queries in 30 seconds, and not 1? And why do still 296 visitors wait in the last line?

<details>
<summary>Answer</summary>

The entry lives 10 seconds, so it must be fetched three times. At the very beginning there is no old answer that could be given out. So the visitors of the first 0.3 seconds wait. If you fill the cache before the doors open, nobody waits.

</details>

## Step 2: How many workers?

```bash
python -m scale backlog
```

With 12 workers the longest wait is 7 minutes. Sofia says: five at most, otherwise people call. Open `scale/backlog.py`, find `("12 workers", 12, None)` in `main`, and find the smallest number that is enough.

<details>
<summary>Answer</summary>

14 workers: 3.8 minutes. With 13 it is 5.2.

</details>

Now the second half of the output: the server that works at 100 percent and helps nobody. At which second does it tip over? Why does it not recover, although fewer people come at the end?

## Step 3: The man at the door

```bash
python -m scale limiter
```

Try to beat the token bucket. In `scale/limiter.py` you find the clever client. When would **you** send your 200 requests to get as many as possible through? Try two ideas.

## Step 4: The storm

```bash
python -m scale retries
```

```text
the clients try again               most calls in one second  clients who gave up
again after 0.2 seconds                                1,200                  818
backoff: 0.4, 0.8, 1.6 ... seconds                       500                    0
backoff with jitter                                      647                    0
```

In this table backoff with chance looks a little worse than without. In the last table, with 2,000 dashboards, it is fifty times better. Why? Say it in one sentence to a colleague who wants to leave out the chance.

<details>
<summary>Answer</summary>

In the first case the clients come one after the other, they are already spread. In the second case all of them fail in the same moment, and without chance they stay together for ever.

</details>

## Step 5: Your own code

Look for retries in what you have built: `03-platform-backend/project/tools/watch.py`, `04-ops-dashboard/project/src/live.ts`, `06-agents-integration/project/agent/calling.py`. For each: how long is the pause, does it grow, is there chance, and when does it give up?

## You are finished when

- [ ] you have a guess and a result for each step
- [ ] you know how many workers Sofia needs
- [ ] you can explain jitter in one sentence

## If something does not work

| What you see | What to do |
|---|---|
| Your numbers are the same as ours | That is right. The simulations use a fixed chance, so everybody sees the same |
| `BrokenPipeError` | You used `\| head`. It does no harm |

## Clean up

`git checkout scale/`

Next: [Lab 7.3, Four drawers](lab-7-3-four-drawers.md)
