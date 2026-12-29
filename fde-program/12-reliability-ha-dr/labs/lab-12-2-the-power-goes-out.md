# Lab 12.2: The power goes out

| | |
|---|---|
| **Time** | 2 hours |
| **Cost** | 0 |
| **AWS services** | none. You build by hand what RDS Multi-AZ does for you |
| **You need** | Docker, Python, lessons 12.2 and 12.3 |
| **You learn** | What "confirmed" is worth, how a takeover works, and what to do with two bosses |

Two real PostgreSQL servers, `db-a` and `db-b`. Between them there is a small program that makes every message late, as if they stood far apart.

## Step 1: Start

```bash
cd fde-program/12-reliability-ha-dr/project
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cd replica-lab
python replica.py up
```

```text
db-a   TAKES ORDERS   0 orders   (followed by db-b, 3 ms behind, does not wait for it)
db-b   follows the other one, only reading   0 orders
```

Try to write into the follower:

```bash
docker compose exec db-b psql -U meridian -c "insert into orders (number, customer) values (1, 'me')"
```

```text
ERROR:  cannot execute INSERT in a read-only transaction
```

## Step 2: The drill

```bash
python replica.py drill
```

Eight customers order without a break. After six seconds the place of db-a loses its power.

```text
  0.0 s  the place where db-a stands has no power, and its line is dead
  1.5 s  the guard has asked 3 times without an answer: db-b, take over!
  1.6 s  the first order on db-b

Nobody could order for 1.8 seconds.
2,306 orders were confirmed by db-a. 0 of them do not exist on db-b.
```

Your numbers will be a little different. Now put the second server on another continent:

```bash
python replica.py drill --distance 100
```

How many confirmed orders are lost? **Before** you try the next command, write down: what will `--sync` make better, and what worse?

```bash
python replica.py drill --distance 100 --sync
```

## Step 3: All four at once

```bash
python replica.py compare
```

This takes a bit more than a minute. Our result:

```text
                                                       orders/s  one order  closed for  lost orders
next building, does not wait                                374       1 ms       1.8 s            0
next building, waits (RDS Multi-AZ)                         315       5 ms       1.7 s            0
far away, does not wait (read replica, other region)        376       1 ms       1.8 s           40
far away, waits                                              36     204 ms       1.9 s            0
```

Write one sentence for Daniel for each line. Without the words "synchronous" and "replication".

## Step 4: A nervous guard

In `replica.py`, find `ENOUGH_MISSES = 3`. Set it to 1 and repeat the drill. Faster, isn't it? Then why is 3 better? Think of one second of hiccup in the network. Put it back.

## Step 5: Two bosses

```bash
python replica.py split
```

Read each line slowly. The important place:

```text
  only on db-a: 41 orders    only on db-b: 1162 orders    on both: 2,272
This is called split brain. Both are right and both are wrong, and it gets worse every second.
```

Open `rescued-orders.csv`. These are people who have a confirmation from us. You are on duty. What do you do with the list, today, at 21:40? Write down three steps. (Would all of them have ordered again? How do you find out without calling 41 people?)

## Step 6: With your own hands

Now without the script. `python replica.py up`, and in a second terminal:

```bash
docker compose kill db-a                                                   # the accident
docker compose exec db-b psql -U meridian -c "select pg_promote()"         # you are the guard
python replica.py status
```

Which step has been forgotten here, although it is the most important one? (Lesson 12.3: "First cut off the old one …")

## You are finished when

- [ ] You can say from memory which setting loses what
- [ ] You have a plan with three steps for the rescued orders
- [ ] You can explain to a friend why two members cannot decide who is right

## If something does not work

| What you see | What to do |
|---|---|
| `port is already allocated` | Something uses 5441, 5442 or 5443. `docker ps` shows it |
| `Cannot connect to the Docker daemon` | Start Docker Desktop, or `sudo service docker start` |
| Your computer is slow, and you see fewer orders per second | Fine. Compare your four lines with each other, not with ours |
| `No module named psycopg` | The environment is not active: `source ../.venv/bin/activate` |

## Clean up

```bash
python replica.py down
```

Next: [Lab 12.3, Oops](lab-12-3-oops.md)
