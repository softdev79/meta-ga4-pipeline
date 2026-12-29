# Lab 7.4: The dress rehearsal

| | |
|---|---|
| **Time** | 2 hours |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | Lesson 7.8. Close other programs first |
| **You learn** | To prove a design, one protection at a time |

Black Friday on your laptop, one tenth of the size: 200 requests per second against one backend that can do 133.

## Step 1: Your bet

Write it down before you start. For each step: how many percent of the pages arrive?

| Step | My bet | Result |
|---|---|---|
| 1 as it is today | | |
| 2 + a limit for the waiting line | | |
| 3 + a cache of 5 seconds | | |
| 4 + single flight, stale answers | | |
| 5 + a queue for orders | | |
| 6 like 1, and the backend is down for 3 s | | |
| 7 like 5, and the backend is down for 3 s | | |

## Step 2: Curtain up

```bash
python -m rehearsal.run
```

It takes a little more than a minute. This is what we got:

```text
step                                 pages delivered  half below  99% below  backend calls per s  orders accepted  orders saved
-------------------------------------------------------------------------------------------------------------------------------
1 as it is today                                 54%    1,028 ms   1,972 ms                  196         18 of 32            29
2 + a limit for the waiting line                 69%      384 ms     416 ms                  136         32 of 32            32
3 + a cache (5 s)                               100%        2 ms     151 ms                   84         32 of 32            32
4 + single flight and stale answers             100%        1 ms     106 ms                   82         32 of 32            32
5 + a queue for orders                          100%        1 ms     107 ms                   82         32 of 32            32
6 step 1, backend down for 3 s                   55%      494 ms   1,338 ms                  196         19 of 32            19
7 step 5, backend down for 3 s                   82%        1 ms     111 ms                  100         32 of 32            32
```

If you see *Warning: your computer was ... behind*, use `--rps 100` and slow down the backend too: in `rehearsal/backend.py` set `asyncio.Semaphore(2)`.

## Step 3: Four questions

Answer in writing, with one or two sentences each. These are the questions that you will hear in the meeting.

1. In line 1, 18 orders were accepted and 29 saved. Tell the story of one of the 11 customers.
2. Line 2 has not one server more. Why does everything get better?
3. Line 5 looks like line 4. Why do we still pay for the queue?
4. In line 7, 18 percent of the pages are missing although we have old answers. Which pages are these?

<details>
<summary>Our answers</summary>

1. They pressed *Buy*, waited two seconds, saw an error, and left or tried again. The order exists. Tomorrow a parcel comes that they do not expect, or two.
2. The backend works only on requests of people who are still there. The others hear at once that it is full, and come back.
3. For line 7. On a good day a queue is boring.
4. Products that nobody had asked for before the outage. There is no old answer for them.

</details>

## Step 4: Build one yourself, a warm cache

The slowest one percent, 107 ms, are the first visitors of each product. Fill the cache before the doors open: with `WARM=500` the shop asks for the products P0 to P499 at the start (P0 is the most popular one).

Two traps wait for you in `rehearsal/shop.py`. The backend can only do 4 things at once, and it may still be starting when your code begins. A shop that dies because it wanted to be warm would be embarrassing. Then add a line to `STEPS` in `run.py`:

```python
    ("8 step 5 + a warm cache", ALL | {"WARM": "500"}, False),
```

and change `range(1, 8)` to `range(1, 9)`. Run it with `--step 8`.

<details>
<summary>Our solution</summary>

Before `life`:

```python
async def warm(count: int) -> None:
    """Ask for the favourites before the doors open, 4 at a time. The backend may still be starting: wait, do not die."""
    for start in range(0, count, 4):
        for _ in range(50):
            answers = await asyncio.gather(*(product(f"P{n}") for n in range(start, start + 4)), return_exceptions=True)
            if not any(isinstance(a, Exception) for a in answers):
                break
            await asyncio.sleep(0.2)
```

In `life`, before `workers = ...`:

```python
    await warm(int(os.environ.get("WARM", 0)))
```

```text
8 step 5 + a warm cache             100%        1 ms      44 ms                  140         32 of 32            32
```

107 ms became 44. And the backend got **more** calls, not fewer: the warming counts as well, and all 500 entries become old at the same time. What would you change next?

</details>

## Step 5: What it does not show

Write three sentences for the design document: what we tested, how it differs from reality, and what we would test next.

## You are finished when

- [ ] your bets and the results stand side by side
- [ ] the four questions are answered
- [ ] your own step 8 works, also when the backend starts late

## If something does not work

| What you see | What to do |
|---|---|
| `address already in use` | An old run is still there. Find it with `ps aux \| grep rehearsal` and stop it |
| Step 8 shows 0% | Your shop died at the start, because the backend was not ready. This is trap number two |
| Everything is much worse than here | Is a browser with 30 tabs open? Is the laptop on battery? |

## Clean up

The program stops its servers itself. `git checkout rehearsal/` or keep your step 8.

Next: [Lab 7.5, A wave on AWS](lab-7-5-a-wave-on-aws.md)
