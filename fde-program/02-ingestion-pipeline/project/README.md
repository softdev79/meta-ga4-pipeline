# Project 2: The night service

*Time: 16 to 20 hours. Cost: 0, or a few minutes of free AWS services if you do step 6. Do the four labs first.*

Friday, eleven o'clock. Arjun is happy with the list. Then he puts a USB stick on your table.

"And this is the sheet from Bhiwandi. My people write by hand which parcels are waiting, because the scanner does not know it. Can you put that next to the orders? Every night?"

You open it. Somebody has written `tomorrow` into the column for the date.

## What you hand in

A repository of your own, for example `meridian-ingest`:

```text
meridian-ingest/
  README.md                    how to install, run and test it, in ten lines
  pyproject.toml
  src/meridian_ingest/         the night service, plus your new source
  tests/                       your tests for the sheet, written first
  docs/data-contract.md        what Bhiwandi promises, and what you do when it is different
  docs/runbook.md              for the person who is called at three in the morning
  docs/data-quality.md         one page for Harish, Grace and Arjun, with numbers
```

You may start with our code from `src/`. Copy it, read it, and change what you do not like. The new source is yours alone.

## The steps

**1. Look first.** The sheet is [samples/warehouse-sheet.csv](samples/warehouse-sheet.csv). Before you write a single line of code, find out with SQL, Python or a spreadsheet program:

- How many rows, and how many different order numbers?
- Which ways to write the date and the warehouse are there?
- Is there something in it that you should not store at all?

**2. Ask.** Write down your questions for Arjun. We give you his answers here, but write yours before you open them:

<details>
<summary>What Arjun says</summary>

- "In Bhiwandi we write the day first, always."
- "BHIW, Bhiwandi, bhi: that is all us. Sorry."
- "Some orders are in there twice. The export stopped in the middle, and we started it again."
- "The telephone numbers? No, for that list nobody needs them. They were simply in the old form."
- "If there is no date, call me, do not invent one. A parcel without a date is usually one that somebody has lost."

</details>

**3. Tests first.** Write at least eight tests before the code: each way to write a date, each way to write a warehouse, a date that does not exist, an order that comes twice, and one that proves that no telephone number is stored anywhere, **not even in quarantine**.

**4. Build it.** A model for the row, a function that reads the file as a stream, the good ones into a table, the bad ones into quarantine. Start it three times in a row. The result must be the same each time.

Your numbers, if everything is right:

| | |
|---|---|
| Rows in the sheet | 634 |
| Different orders | 620 |
| Bad rows | 40 |
| Orders in quarantine | 39 |
| Orders in the table | 581 |
| Waiting parcels | BHI 40, BLR 32, GGN 29 |

40 bad rows, but 39 orders in quarantine. Do you see why? Explain it in your README.

**5. The papers.** Fill in the [data contract](../templates/data-contract.md) and the [runbook](../templates/runbook.md). Then give the runbook to a friend who knows nothing about the project. Break the pipeline (stop the database, make a rule too strict) and let them repair it, alone, only with the paper. Do not help. Write down where they got stuck, and make the paper better.

**6. In the cloud (optional).** Add your sheet to the export and to the alarm clock from [lab 2.4](../labs/lab-2-4-a-file-that-proves-itself.md). Tip: the names of the expected files stand in one line of the template.

**7. Show it.** Five minutes for Harish: pull the plug while he watches, start it again, prove that nothing is missing. This demo convinces more than any slide.

## How it is judged

| | 0 points | 1 point | 2 points |
|---|---|---|---|
| **Correct** | Numbers are different from the table | Numbers fit after the first run | They fit after the third run and after a crash too |
| **Never guess** | Bad dates get a default value | Bad rows are parked | Parked with every reason, in words for Bhiwandi |
| **Private data** | Telephone numbers are stored | Not in the table | Not in the table, not in quarantine, not in the log, and a test proves it |
| **Tests** | Only the sunny day | Refusals are tested too | Written first (Git shows it), one of them crashes the run |
| **Restart** | Start by hand after cleaning up | The same command goes on | The same, and a paper that says why it is safe |
| **Readable** | One long file | Clear parts | Each file has one job, names say what they mean, `ruff` finds nothing |
| **Papers** | Missing | Contract and runbook are filled in | A stranger has repaired the pipeline with the runbook |
| **Silence** | Nobody notices when it does not run | There is a log | Somebody gets a message when nothing came |

12 of 16 points are good. With 14 you can show it in an interview.

## Compare

One way to do it is in [solution/warehouse_sheet.py](solution/warehouse_sheet.py), about 120 lines:

```bash
python solution/warehouse_sheet.py samples/warehouse-sheet.csv
```

```text
634 rows read, 594 good, 40 bad
581 orders stored, 39 orders parked
waiting parcels: BHI 40, BLR 32, GGN 29
```

Look at it when yours is finished. Then find two things that yours does better.

## What is in this folder

| Folder | What it is |
|---|---|
| `src/meridian_ingest/` | The night service. Start with `pipeline.py` |
| `tests/` | 72 tests: `python -m pytest` |
| `tools/measure.py` | Three experiments: memory, pages, batches |
| `tools/old_system.py` | Plays the people who work with the old system |
| `aws/landing.yaml` | The bucket, the checker and the alarm clock |
| `samples/`, `solution/` | The sheet from Bhiwandi, and our way to load it |

All settings are environment variables:

| Name | Default | |
|---|---|---|
| `LEGACY_SOURCE` | `sqlite` | or `sqlserver` |
| `LEGACY_PATH` | the file from Module 1 | for `sqlite` |
| `LEGACY_HOST`, `LEGACY_USER`, `LEGACY_PASSWORD` | `127.0.0.1`, `svc_meridian_ingest`, empty | for `sqlserver` |
| `TARGET_URL` | `sqlite:///landing.db` | also PostgreSQL: `postgresql+psycopg://...` |
| `BATCH_SIZE`, `MAX_BAD_RATE` | `500`, `0.05` | |

Next: [Module 3, The Platform Backend](../../03-platform-backend/README.md). The clean orders are there. Now customers want to place new ones.
