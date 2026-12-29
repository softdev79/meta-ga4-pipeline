# Lab 7.1: Numbers before boxes

| | |
|---|---|
| **Time** | 90 minutes |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | Python 3.11 or newer, lessons 7.1 and 7.2, a pencil |
| **You learn** | To calculate a system before you draw it |

## Step 1: Start

```bash
cd fde-program/07-system-design/project
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

The simulations need nothing but Python. The packages are for labs 7.4 and 7.5.

## Step 2: First by hand

Close the computer. On paper: 3,456,000 requests per day, 50 times more on Black Friday, 20,000 orders on a normal day. An answer takes 60 ms.

1. Requests per second on a normal day, and on the big day?
2. Orders per second on the big day? And in the busiest minute?
3. How many requests are inside at the same moment?

Then compare:

```bash
python -m scale estimate
```

```text
  normal day            40 requests per second   (3,456,000 per day / 86,400 seconds)
  Black Friday       2,000 requests per second   (50 times more)
  of these              40 change something          (2%)
  orders              11.6 per second on average    (plan for 3 times more in the busiest minute)
  in the system        120 requests at any moment    (Little's law: 2,000 per second x 0.06 seconds)
```

## Step 3: What if ...?

Change **one** number at a time, and write down how many copies of the backend you need, without and with a cache:

| What if | Command | Without | With |
|---|---|---|---|
| as planned | `python -m scale estimate` | 26 | 2 |
| 100 times | `... --peak-factor 100` | | |
| your backend does only 60 per second | `... --one-copy 60` | | |
| the cache answers only 80% | `... --hit-rate 0.8` | | |
| the database gets slow: 600 ms | `... --latency-ms 600` | | |

In the last line the number of copies stays the same. What changes instead, and why should it worry you?

If you still have your own number from the load test of lab 3.3, use it as `--one-copy`.

## Step 4: The slow colleague

```bash
python -m scale balancer
```

```text
strategy     half of all below  99% below  sent to the slow server
------------------------------------------------------------------
round robin              48 ms  77,137 ms                    10.0%
random                   49 ms  77,177 ms                     9.9%
least busy               46 ms     216 ms                     3.2%
two choices              46 ms     225 ms                     3.5%
```

Open `scale/balancer.py`. Find the line where a server is chosen for *two choices*. It is surprisingly short.

Now make the slow server **twice** as slow instead of four times (change it in the file). Is round robin all right now? Take it back with `git checkout scale/balancer.py`.

## Step 5: The finger test

Draw Meridian as it is today: browser, CloudFront, the server with nginx, backend and worker, PostgreSQL, Redis, the copilot and the agent. Put your finger on each box: **what if it is gone?** Write one word next to each: *nothing*, *slower*, *no orders*, *everything*.

Then mark the box you would secure first. It need not be the most expensive one.

## You are finished when

- [ ] you have done the envelope by hand before you saw the result
- [ ] your table has all five lines
- [ ] you have a drawing with a word next to every box

## If something does not work

| What you see | What to do |
|---|---|
| `No module named scale` | You are not in `07-system-design/project` |
| Your number for the busiest minute is 11.6 | That is the average. Take it times three |

## Clean up

Nothing runs. Keep the drawing, you need it in the project.

Next: [Lab 7.2, Crowds](lab-7-2-crowds.md)
