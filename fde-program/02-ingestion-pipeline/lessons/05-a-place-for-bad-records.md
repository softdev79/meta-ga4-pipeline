# Lesson 2.5: A place for bad records

*Reading: 11 minutes. You need: lesson 2.4.*

At an airport, one suitcase has no label. What do they do? They do not stop the whole belt. They do not throw the suitcase away. They also do not write "probably Delhi" on it. They put it into a special room with a note, and somebody looks for the owner.

In software this room is called **quarantine**, or *dead letter queue*.

## Three wrong ways and a right one

| What you do with a bad row | What happens |
|---|---|
| Stop the program | One typing mistake, and nobody gets a list |
| Skip it with a line in the log | An order has disappeared, and the log says it on page 312 |
| Repair it in silence | A wrong number that looks right |
| **Park it, complete, with all reasons** | The good ones go on, the bad one waits for a person |

What we store about a parked record:

```sql
CREATE TABLE quarantine (
    entity     TEXT,        -- orders
    source_key TEXT,        -- 100167
    reasons    TEXT,        -- ["ORD_DT: unreadable date '31/02/2026 10:00'"]
    payload    TEXT,        -- the whole raw row, exactly as it came
    run_id     TEXT,        -- in which night
    PRIMARY KEY (entity, source_key)
);
```

The **raw row** is important. Tomorrow somebody will ask "But what did it look like?", and by then the old system may show something else.

```bash
python -m meridian_ingest quarantine
```

```text
problem                     times
--------------------------  -----
total does not match lines  98
unknown customer            53
bad quantity                31
bad date                    29
unknown product             27

238 records are waiting. First 5:
  orders 100016: lines.0.QTY: Input should be greater than 0
  ...
```

The first table is for the meeting with Harish and Grace: "98 orders have a total that does not fit. Which number is right, the header or the lines?" That is a question for Finance, not for you.

## Some checks need other data

`ORD_DT` you can check alone. But "does this customer exist?" needs the list of customers. That is why the order of loading matters:

```python
ORDER_OF_LOADING = [("customers", Customer), ("products", Product), ("stock", Stock), ("orders", Order)]
```

Parents first, children last. If you load orders first, on a fresh database every order has an unknown customer, and 12,000 records go into quarantine.

## One bad row is a mistake. A hundred are a message

Now the opposite case. It is Wednesday, and in Bhiwandi they are proud of their new scanner. It writes dates like `2026.11.20 14:05`, with dots. Nobody told you. In this night **every** order from Bhiwandi is bad.

If the program parks them all in silence, Arjun gets a list without his biggest warehouse. So there is a limit:

```python
if report.read >= min_sample and report.bad_rate > max_bad_rate:      # 200 records, 5 percent
    raise TooManyBadRecords(...)
```

```text
STOPPED: 100.0% of 250 records are bad (limit 5.0%)
Nothing is lost. Look at `python -m meridian_ingest quarantine`, talk to the data owner, then run again.
```

It ends with exit code 2, and somebody gets a message. Better no list and a telephone call than a list where 4,000 parcels are missing.

Why 5 percent? Normally we see 2 percent. The limit must be above the normal noise, and far below a disaster. There is no perfect number. There is only a number that you chose, wrote down, and look at again after a month.

## How does a parked record come back?

There are two ways, and beginners forget the second one.

**Somebody corrects it in the old system.** Bhiwandi changes the date of order 100167. The old system gives the row a new, higher `ROW_VER`. So it stands behind our bookmark, tonight's run reads it, finds it good, loads it, and deletes it from quarantine. You do nothing.

**Your rule was wrong.** The orders of the new scanner are fine. Your list was too short. You add `%Y.%m.%d %H:%M` and start again:

```text
Nothing new since the last run.
```

Of course. The bookmark has already passed these rows, and nobody changed them in the old system. They would wait for ever. For this case there is a command that takes the raw rows out of quarantine and checks them with today's rules:

```bash
python -m meridian_ingest replay
```

```text
480 parked records checked again: 242 are good now, 238 stay parked.
```

This works only because we kept the whole raw row. In lab 2.3 you play this story from the first call to the last command.

## Who empties the room?

A quarantine that nobody looks at is a waste basket with a nice name. Agree on three things in the first week:

1. **Who?** Each kind of problem has an owner. Dates: Bhiwandi. Totals: Finance. Unknown products: the shop team.
2. **When?** Every Monday, ten minutes, with the table from above on the screen.
3. **Where is it repaired?** In the old system, where it was typed. If you correct it in your copy, the next night brings the mistake back.

And watch the trend. 238 parked orders are normal here. 238 yesterday and 600 today are a message.

## Try it

```bash
python tools/old_system.py repair 100167     # somebody in Bhiwandi corrects one date
python -m meridian_ingest run
python -m meridian_ingest quarantine --limit 1
```

```text
entity  read  loaded  quarantined
------  ----  ------  -----------
orders  1     1       0
...
237 records are waiting. First 1:
```

## What goes wrong

- **Private data in quarantine.** The raw row is a copy. If it contains names and telephone numbers, your quarantine is a new place that must be protected. Our safe views from Module 1 leave them out before they reach us.
- **The limit is checked only at the end.** Then the damage is done. We check after each batch.
- **Reasons for programmers.** `ValidationError: 1 validation error for Order` helps nobody in Bhiwandi. Write it so that the person who must act understands it.

## Remember

- Park it whole, with every reason. Never drop, never guess.
- A few bad rows are normal, many bad rows are a message: stop and ask.
- Corrected data comes back by itself. A corrected rule needs a replay.

## Check yourself

**1. Why do we store the whole raw row and not only the order number?**

<details>
<summary>Answer</summary>

You can show the owner exactly what came. And after you have repaired a rule, you can check the same row again without asking the old system.

</details>

**2. You repaired the rule for dates. The next run says "Nothing new". Is the program broken?**

<details>
<summary>Answer</summary>

No. The bookmark has passed these rows, and nobody has changed them. Use `replay` to check the parked records with the new rule.

</details>

**3. Harish asks you to correct the 98 wrong totals quickly in the new database. What do you say?**

<details>
<summary>Answer</summary>

"I do not know which number is right, the header or the lines. Grace can decide that. When it is corrected in the old system, it arrives here by itself. If I correct it here, both systems tell a different story from then on."

</details>

Next: [Lesson 2.6, Pull the plug](06-pull-the-plug.md)
