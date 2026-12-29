# Lab 2.2: Pull the plug

| | |
|---|---|
| **Time** | 75 minutes |
| **Cost** | 0. Everything runs on your computer |
| **You need** | Lab 2.1, lessons 2.3, 2.6 and 2.7. Docker only for step 5 |
| **You learn** | To break your own program before somebody else does it |

Harish does not ask "Does it work?" He asks: "What happens when I restart the machine at the worst moment?" Today you find out, and you write down the answer.

Work in `02-ingestion-pipeline/project` with the virtual environment from lab 2.1.

## Step 1: Kill it

`kill -9` ends a program at once. It cannot say goodbye, like after a power cut. With tiny batches the run is slow enough to hit it:

```bash
rm -f landing.db*
BATCH_SIZE=5 python -m meridian_ingest run & sleep 2; kill -9 $!
python -m meridian_ingest status
```

```text
orders       6013
order_lines  12905
quarantine   132
...
run_id        started_at                 status   records_read  records_loaded  records_quarantined
------------  -------------------------  -------  ------------  --------------  -------------------
af6b1ab457e8  2026-12-07T02:13:59+00:00  running  None          None            None
```

Your numbers will be different. If the run was already finished, take `sleep 1`. If there are no orders yet, take `sleep 3`.

Now the important command. It is the same as always:

```bash
python -m meridian_ingest run
python -m meridian_ingest verify
```

Four times `PASS`? Then calculate it by hand once: orders + quarantine before the restart, plus the rows read after it. It must be 12,000.

## Step 2: Now break the protection

You believe that the order of things matters? Prove it. Open `src/meridian_ingest/pipeline.py` and find this line:

```python
                with target.transaction() as con:  # data + quarantine + bookmark: all or nothing
```

Put these three lines **in front of** it, with the same indentation:

```python
                with target.transaction() as con:
                    target.save_checkpoint(con, entity, rows[-1]["ROW_VER"])
                after_batch(entity, number)
```

Now the bookmark is saved first, alone. Then run the tests:

```bash
python -m pytest -q
```

```text
FAILED tests/test_pipeline.py::test_pulling_the_plug_anywhere_gives_the_same_result[crash_at0]
FAILED tests/test_pipeline.py::test_pulling_the_plug_anywhere_gives_the_same_result[crash_at1]
...
5 failed, 65 passed, 2 skipped in 7.28s
```

Look at one failure and find the missing rows. Notice: `python -m meridian_ingest run` still works perfectly. Only when the plug is pulled at the wrong moment do orders disappear, and nobody would ever see it.

Remove the three lines again. All tests must be green.

## Step 3: Measure

Do not believe the pictures in lesson 2.3. Make your own:

```bash
python tools/measure.py memory
python tools/measure.py pages
python tools/measure.py batches
```

Fill in this table:

| Experiment | Ours | Yours |
|---|---|---|
| Everything in a list / as a stream | 19.6 MB / 1.7 MB | |
| Page 999 with OFFSET / with a bookmark | 10.4 ms / 0.4 ms | |
| One record per batch / 500 per batch | 9.0 s / 0.7 s | |

**Question 1.** Is a batch of 1 much slower on your machine than on ours, or much faster? What does this say about your disk?

## Step 4: Too much is bad

The limit is five percent. Set it lower and see what happens:

```bash
rm -f landing.db*
MAX_BAD_RATE=0.01 python -m meridian_ingest run; echo "exit code $?"
```

```text
STOPPED: 1.0% of 6720 records are bad (limit 1.0%)
Nothing is lost. Look at `python -m meridian_ingest quarantine`, talk to the data owner, then run again.
exit code 2
```

**Question 2.** What stands in `status` now, and what does the next `run` with the normal limit do?

## Step 5: The network (with Docker)

If you still have the SQL Server from lab 1.3, start it. Then use it as the source:

```bash
docker start meridian-legacy
pip install -e ".[sqlserver]"
export LEGACY_SOURCE=sqlserver LEGACY_PASSWORD='...the password from lab 1.3...'
rm -f landing.db*
python -m meridian_ingest run
```

The same table as with the small file. Not one line of `pipeline.py` had to change.

Now a wrong password, then no server at all:

```bash
LEGACY_PASSWORD=wrong python -m meridian_ingest run
docker stop meridian-legacy
python -m meridian_ingest run
```

The wrong password stops it at once. Without a server it tries five times, waits longer and longer, and then it shows the real error. Try it once more, and start the container in a second window while the program is waiting.

At the end: `unset LEGACY_SOURCE LEGACY_PASSWORD`.

## Step 6: Write the answer for Harish

Five sentences, no technical words: What happens when the machine restarts at the worst moment? What must he do then? How does he see that all is well?

## You are finished when

- [ ] you have killed the program and the second run repaired everything
- [ ] you have seen five red tests, and all are green again
- [ ] your table has numbers from your machine
- [ ] Harish could understand your five sentences

## If something does not work

| What you see | What to do |
|---|---|
| `kill: no such process` | The run was faster than you. Take a smaller `sleep` or `BATCH_SIZE=1` |
| `IndentationError` in step 2 | The three lines need exactly the same number of spaces as the line below |
| `Login failed` with the right password | Did you use quotes? A `!` or `$` in the password has a meaning for the terminal. Take single quotes: `'...'` |
| The tests are still red after step 2 | `git diff src` shows what is different from the original, `git checkout src` puts it back |

**Answer to question 1.** Each batch waits until the disk says "it is really there". On a slow disk, or in a virtual machine, a batch of 1 can take a minute. On a fast disk maybe three seconds. The time for 500 is nearly the same everywhere.

**Answer to question 2.** The last run has the state `failed`, with the reason in the column `note`. Everything up to that batch is saved, good ones and parked ones. The next run goes on behind the bookmark.
