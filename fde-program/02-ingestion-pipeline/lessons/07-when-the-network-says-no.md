# Lesson 2.7: When the network says no

*Reading: 12 minutes. You need: lesson 2.6.*

In the third week, the program stops at 02:11 with this message:

```text
OperationalError: connection reset by peer
```

At 08:30 somebody starts it by hand. It works at once. What was wrong? Nothing. A switch in the server room had restarted itself, for four seconds.

A network is not a cable in your computer. It is a road, and on a road there is sometimes a cow. The program must be able to wait a moment.

## Can it heal by itself?

This is the only question you need. Put every error into one of two boxes:

| It can heal by itself | It cannot |
|---|---|
| Connection cut, timeout | The password is wrong |
| "Server is busy", "try later" | The table does not exist |
| The database restarts | The date is 31 February |
| | A bug in our own code |
| → **try again** | → **stop at once and say why** |

In our code the first box has its own type of error:

```python
class TransientError(Exception):
    """A dropped connection, a timeout, a busy server. Worth another try."""
```

*Transient* means: it passes. `sources.py` decides what goes into this box, because only this file knows the database:

```python
except (pymssql.OperationalError, pymssql.InterfaceError) as err:
    self.con = None                       # the next try opens a fresh connection
    if "18456" in str(err):               # SQL Server: login failed
        raise PermissionError("SQL Server refused the login ...") from None
    raise TransientError(str(err)) from err
```

Look at the special case. A driver often uses the same error for "server not reachable" and for "wrong password". If you try a wrong password five times, SQL Server may **lock the account**. Then nobody can log in, and your program has made a small problem into a big one.

## How long do you wait?

You call a friend, and the line is busy. You do not press the button again fifty times in ten seconds. You wait a little, then longer, then much longer:

```python
wait = random.uniform(0, min(cap, base * 2 ** (attempt - 1)))
```

`base` is half a second. So the upper limits are 0.5, 1, 2, 4 seconds and so on, but never more than `cap`, twenty seconds. This is **exponential backoff**.

And why `random`? Think of a hundred programs that all lost the connection in the same moment. If they all wait exactly one second, all hundred come back in the same moment. The server has just stood up, and a hundred people jump on its back.

![With the same waiting time everybody comes back together](../images/jitter.png)

The dice spread them out. This is called **jitter**, and it costs one word of code. In Module 7 you see what happens to a whole system without it.

After five tries we give up and throw the **real** error, not a new one like "something went wrong". Somebody has to work with it in the morning.

## No question without an end

A second kind of trouble is worse than an error: silence. You ask the database, and no answer comes. Not after a second, not after an hour. The program waits politely, until the day when somebody restarts the machine.

So every question to another machine needs an end:

```python
login_timeout=5, timeout=60
```

Five seconds to say hello, sixty seconds for one batch. A batch normally needs less than one second. Sixty is much too long and still a hundred times better than "for ever".

**Rule: no call over a network without a timeout.** Many libraries wait without an end if you say nothing. Look it up for every library that you use.

## Speak so that a machine can listen

Our program writes one line for each batch, and each line is a small JSON object:

```bash
python -m meridian_ingest --log-level INFO run
```

```text
{"ts": "2026-12-07T02:13:04.017+00:00", "level": "INFO", "msg": "run started", "run_id": "bc455a710f94", "batch_size": 500}
{"ts": "2026-12-07T02:13:04.026+00:00", "level": "INFO", "msg": "batch loaded", "run_id": "bc455a710f94", "entity": "customers", "batch": 1, "loaded": 500, "quarantined": 0, "row_ver": 1500}
```

Compare it with `print("batch 1 done!!")`. With the JSON line you can later ask questions: "Show me all batches with more than ten parked records, in the last month." These are called **structured logs**.

Three details:

- **`run_id`** stands in every line. When two runs mix in one file, you can still pull them apart.
- **UTC**, the time without a country. India is 5 hours 30 minutes ahead. The logs of five servers can only be compared when they use the same clock.
- **Logs go to `stderr`, results go to `stdout`.** These are two exits of every program. So `python -m meridian_ingest status > report.txt` gives a clean report without log lines in between.

What never belongs in a log: passwords, tokens, names and telephone numbers of customers. A log is read by many people and copied to many places.

## Try it

Give the program a wrong password for a server. If you have the SQL Server container from Module 1 running:

```bash
pip install -e ".[sqlserver]"
LEGACY_SOURCE=sqlserver LEGACY_PASSWORD=wrong python -m meridian_ingest run
```

```text
PermissionError: SQL Server refused the login for 'svc_meridian_ingest'. Check LEGACY_PASSWORD.
```

It stops at once, with one clear sentence. Now stop the container with `docker stop meridian-legacy` and start the program again, with the right password. This time it tries five times:

```text
{"ts": "...", "level": "WARNING", "msg": "transient failure, will retry", "attempt": 1, "wait_s": 0.12, "error": "..."}
{"ts": "...", "level": "WARNING", "msg": "transient failure, will retry", "attempt": 2, "wait_s": 0.1, "error": "..."}
{"ts": "...", "level": "WARNING", "msg": "transient failure, will retry", "attempt": 3, "wait_s": 0.79, "error": "..."}
```

If you are quick and start the container again in the meantime, the run goes on as if nothing had happened.

## What goes wrong

- **Trying again around everything.** `for i in range(5): try: ... except Exception: pass`. A bug now needs five times longer and leaves no trace.
- **Trying again something that is not idempotent.** The answer got lost, but the work was done. Now it is done twice. With our upsert that does no harm. With "pay 500 rupees" it does. That is a big topic in Module 3.
- **Retries on three floors.** The driver tries three times, your function five times, the timetable four times. That makes 60 tries. Decide on **one** floor.

## Remember

- Ask: can this heal by itself? If not, stop at once and say why.
- Wait longer each time, roll the dice, and give up in the end with the real error.
- No network call without a timeout. Logs as JSON, with a `run_id`, without secrets.

## Check yourself

**1. The server answers "too many requests, come back later". Which box?**

<details>
<summary>Answer</summary>

It can heal by itself, so try again. If the answer names a time ("in 30 seconds"), take that time and not your own. The server knows better.

</details>

**2. Why is a random waiting time better than exactly two seconds?**

<details>
<summary>Answer</summary>

When many programs fail together, a fixed time brings them all back together, and the server falls over again. Dice spread them over the time.

</details>

**3. Your program has hung since 02:11 and shows no error. Which line is missing in the code?**

<details>
<summary>Answer</summary>

A timeout for the network call. Without it, waiting for ever is allowed. And something else is missing: somebody who notices that no "run finished" came. That is lesson 2.9.

</details>

Next: [Lesson 2.8, Tests that find real mistakes](08-tests-that-find-real-mistakes.md)
