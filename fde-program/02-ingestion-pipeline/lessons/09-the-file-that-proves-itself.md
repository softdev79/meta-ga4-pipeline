# Lesson 2.9: The file that proves itself

*Reading: 13 minutes. You need: lesson 2.8.*

The clean data is in a database inside Meridian's network. The new platform will live in the cloud. So every night a copy has to travel.

Daniel, the CTO, has bad memories: "Last year a partner sent us a file every night. One night the line broke in the middle. We loaded half of the products. The other half disappeared from the shop, and it was Diwali."

How does the receiver know that a file is complete? And how do they know that it is there at all?

## Write it so that nobody can read half of it

Imagine you write a letter, and somebody takes it from the table while you are still writing. That happens with files all the time: one program writes for thirty seconds, another one looks into the folder every ten.

The trick is old and simple. **Write under another name, and rename at the end:**

```python
final, partial = folder / "orders.ndjson.gz", folder / "orders.ndjson.gz.partial"
with gzip.open(partial, "wt", encoding="utf-8") as out:
    for batch in source.stream(entity, size=batch_size):
        for row in batch:
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
partial.replace(final)              # one moment: before it nothing is there, after it everything
```

Renaming is one single step for the operating system. A reader sees no file or the whole file, never a half one.

The format is called **NDJSON**: one JSON object in each line. A normal JSON file is one big list, and you must read all of it before you understand anything. NDJSON you can read line by line, as a stream. `.gz` means that it is compressed: 12,000 orders with all their lines need 674 kilobytes.

And it is written as a stream too. The file may be bigger than the memory of the machine.

## The promise

Next to each file we put a second, tiny one, the **manifest**:

```json
{
  "entity": "orders",
  "file": "orders.ndjson.gz",
  "rows": 12000,
  "bytes": 673943,
  "sha256": "70d3357614fe0701197ce77c5c7ab63222d74a69dde19fcadb0ce63023ba25db",
  "created_at": "2026-12-07T02:22:43+00:00"
}
```

It is like a delivery note: "In this box there are 12,000 orders." The receiver opens the box, counts, and compares.

`sha256` is a **checksum**, a fingerprint of the file. Change one single letter, and the fingerprint is completely different. So the number of rows tells you if something is missing, and the checksum tells you if something has changed.

**The order of sending matters: first the data, then the manifest.** When the manifest arrives, everything is there. The receiver waits for the manifest and not for the data.

## Somebody who counts again

![The export, the bucket, the checker and the alarm clock](../images/landing.png)

In AWS we use four small services. All of them have a free amount that is far bigger than what we need:

| Service | What it does here |
|---|---|
| **S3** | A bucket, a place for files. Private and encrypted |
| **Lambda** | A small program without a server. It starts when a manifest arrives, and then it is gone |
| **SNS** | Sends the e-mail |
| **EventBridge Scheduler** | An alarm clock |

The Lambda function reads the file as a stream, counts the rows, calculates the checksum and compares. If all is well, it writes a short report. If not, a person gets an e-mail:

```text
Meridian export rejected
landing/customers/dt=2026-12-07/customers.manifest.json
- checksum is different, so the file changed on the way
```

It does **not** crash. For Lambda, a crash means "please try again", and a broken file will still be broken in a minute. Bad data is a message for a person. Only when the checker itself is broken, an alarm of its own rings.

## The sound of nothing

Now the most important question of the whole module. The machine in the server room was switched off on Friday. No export ran. So no file came, no Lambda started, no error happened, nobody got an e-mail. Everything is quiet, and everything looks fine.

**A program that does not run cannot tell you that it does not run.** Somebody else has to notice.

So an alarm clock rings every morning at 06:30, Indian time, and asks: "Are all four files of today here?" If not:

```text
Meridian export missing
No export for 2026-12-07: customers, products, stock, orders
```

This is called a **freshness check** or a *dead man's switch*. The name comes from trains: the driver must press a pedal all the time, and if he does not, the train stops.

Ask this question for everything that runs alone, in all your projects: *How would I notice that it stopped?* If the answer is "somebody would call", you have found your next task.

## Do both sides have the same?

Counting is good, adding up the money is better. In the first weeks, compare every morning:

| | Old system | New platform |
|---|---|---|
| Orders of yesterday | 12,000 | 11,762 + 238 parked |
| Sum in rupees | from Grace's report | from our tables, plus the parked ones |

This is called **reconciliation**, and it is how you win Finance. When both numbers have been equal for ten days, Grace says yes to switching the old report off. Before that, no beautiful screen will convince her.

## Who presses the button at 02:00?

You need a timetable on the machine in the network:

- on Linux a *systemd timer* or *cron*. You learn both in Module 9
- on Windows the *Task Scheduler*, and Harish's team knows it well

Three rules for all of them. Choose an odd minute: at 02:00 everybody's jobs start, at 02:17 nobody's. Never let two runs work at the same time. And look at the exit code.

## Try it

```bash
python -m meridian_ingest export --out exports
cat exports/orders.manifest.json
zcat exports/orders.ndjson.gz | wc -l          # 12000
sha256sum exports/orders.ndjson.gz             # the same letters as in the manifest?
```

Then do lab 2.4 and send the files into your own bucket.

## What goes wrong

- **The manifest is sent first.** The receiver starts to count, and the file is still on its way. Now you get a wrong alarm every night, and after a week nobody reads it.
- **The checker wakes itself up.** A function that writes into the same folder that it listens to starts itself again and again, and the bill grows. Ours listens to `landing/` and writes to `reports/`.
- **The time of the alarm clock.** 06:30 where? AWS thinks in UTC if you say nothing. Write the time zone next to it: `Asia/Kolkata`.
- **An alarm that nobody reads.** The first e-mail from SNS asks for a confirmation. Who does not click on it never gets an alarm.

## Remember

- Write under another name, rename at the end. Data first, manifest last.
- Rows and checksum: the receiver counts again.
- Silence is an error too. Somebody must look at the clock.

## Check yourself

**1. The number of rows is right, but the checksum is different. What does that mean?**

<details>
<summary>Answer</summary>

Something in the content has changed on the way, although no row is missing. Do not use the file. Send it again and compare.

</details>

**2. Why does the Lambda function not simply crash when a file is bad?**

<details>
<summary>Answer</summary>

After a crash, Lambda tries again, and the file will be just as bad. You would get three errors for one problem, and no clear sentence. A bad file is a normal result: write a report, tell a person.

</details>

**3. The export did not run for three days, and nobody noticed. Your colleague says: "We need better error messages." What do you say?**

<details>
<summary>Answer</summary>

There was no error, because there was no program running. Better messages do not help. You need somebody from the outside who looks at the clock and asks: "Where is the file of today?"

</details>

You have finished the lessons. Go on with the [labs](../labs/) and then the [project](../project/README.md).
