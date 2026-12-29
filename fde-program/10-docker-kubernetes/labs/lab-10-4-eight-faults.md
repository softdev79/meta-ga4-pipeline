# Lab 10.4: Eight faults

| | |
|---|---|
| **Time** | 3 hours |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | The running cluster from lab 10.3, lesson 10.10 |
| **You learn** | To find the eight faults that happen in every company, with three commands |

This is the most honest exercise of the module, and it is asked in interviews: "Here is a cluster. Something is broken. Speak while you search."

## The rules

```bash
./broken/broken.sh break 1
```

```text
1. You released a new dashboard. The old one still works, but the new one never arrives.
```

For each one:

1. `./broken/broken.sh check` shows what the customers see.
2. Search only with `get`, `describe`, `logs`, `top`. Do **not** look into `broken.sh`.
3. Write down before the repair: **what** it is, **how** you saw it, and whether **customers** noticed.
4. Repair it yourself, `check` again.
5. Compare: `./broken/broken.sh answer 1`. Then `./broken/broken.sh repair`, and the next one.

Stuck for ten minutes? `./broken/broken.sh hint 1`.

## The tickets

| | Story | Time | Did customers notice? |
|---|---|---|---|
| 1 | The new dashboard never arrives | | |
| 2 | Somebody "only cleaned up" the settings of the copilot | | |
| 3 | One number changed, the new backend does not start | | |
| 4 | The copilot starts and dies, starts and dies | | |
| 5 | The agent is running, but "no available server" | | |
| 6 | The website is down. All containers are green | | |
| 7 | "We need a really fast server." The release hangs | | |
| 8 | A stricter rule on Friday, a broken shop on Monday | | |

Fill in the table. In which three did customers notice nothing, and which line in the YAML do they have to thank for it?

## The exam

```bash
./broken/broken.sh break 0
```

It chooses one and does not tell you which. Start a stopwatch. Under five minutes is good, under two is very good. Do it five times.

Then with a friend: you search and talk, they write down each sentence. Read it later. Did you ask, or did you guess?

## You are finished when

- [ ] eight reports with three sentences each
- [ ] a surprise fault found in under five minutes
- [ ] you can say for each STATUS from lesson 10.10 what you would do

## If something does not work

| What you see | What to do |
|---|---|
| After a repair there are still problems | Wait 20 seconds, new pods need a moment. Then `repair` |
| `repair` does not end | Look with `kubectl -n meridian get pods` for what is hanging. `./cluster.sh deploy` puts everything back |

## Clean up

`./broken/broken.sh repair`

Next: [Lab 10.5, Nobody touches the cluster](lab-10-5-nobody-touches-the-cluster.md)
