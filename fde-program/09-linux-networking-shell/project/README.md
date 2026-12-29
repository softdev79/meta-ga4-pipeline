# Project 9: The keys, please

*Harish has three servers that nobody knows, one month, and a question: "Can I sleep at night after that?"*

At the end you hand over a server that is documented, closed, watched and saved. And a tool box that does it again with the next one.

## What you hand in

```text
ops/
  servers/shop-1.md        the page of the server, from the template
  network.md               a drawing with addresses, ways and doors, and why
  runbook.md               three situations, each with commands, from the template
  scripts/                 at least three own scripts, with tests
  units/                   the services and timers
  restore-proof.md         when you restored what, how long it took, what was missing
  tickets/                 eight short reports from lab 9.3
  handover.md              one page for Harish
```

## The steps

**1. Take stock.** Use the practice server (a fresh one), and as a second one a server of your own: an old laptop, a virtual machine, or the server from lab 9.5. Fill in one page for each.

**2. Set a rule for "good".** Extend `audit.sh` by at least three own checks. Ideas: Is the clock right? Does a certificate end soon? Is a program running that was deleted long ago? Is there swap? Each check has a sentence on what could happen.

**3. Close.** With a dry run that Harish has seen, and an exception list for what stays open. Each exception has a reason, a name and an end date.

**4. Three scripts for the night.** Two from this list, one of your own:

- **Logs in the morning:** run `logreport.sh` over yesterday and send it only if something is strange. What does "strange" mean?
- **New server in ten minutes:** a script that turns a fresh Linux into `shop-1`, twice in a row without an error.
- **A guard for certificates** for five websites.
- **Sync** a folder to a second server, only what is new, and with proof.

Each one needs help, a lock, a dry run if it changes something, and at least two tests. Look at `tests/test_ops_kit.py`: scripts can be tested, too.

**5. The fire drill.** Delete the practice server without preparing. Watch the clock. Bring the shop back with your scripts and your backup. Where did you need something that was only in your head? That goes into the runbook. Then do it again.

**6. Hand over.** Ten minutes with Harish (a friend). They get your runbook, you say nothing, and they must repair the shop, which you have broken.

<details>
<summary>What Harish asks</summary>

- "How do I notice at night that something is broken? And who else?"
- "If you are on holiday, what do I read first?"
- "What did you *not* do?"
- "How much data do we lose in the worst case?" (Since the last backup: up to 24 hours. Is this all right? Whom do you have to ask?)

</details>

## How your work is judged

0 = missing, 1 = there, 2 = good. **12 of 16** is a good result, **14** is ready for an interview.

| Criterion | 2 points means |
|---|---|
| Server page | Somebody who has never seen the server can use it |
| Audit | Three own checks, each with a reason. 0 findings, or a written exception |
| Service | Survives crash and restart, does not run as root, mark under 5 |
| Scripts | Strict, `shellcheck` clean, tested, twice does no harm |
| Backup | A restore with a time and a count of rows, not a promise |
| Network | The drawing says why each door is open. Eight reports in two sentences |
| Alarm | Raises a message for failure **and** for silence |
| Handover | Harish can repair it without you |

## If you want more

- **Under 2.** Bring the mark of the shop under 2 without breaking it. Which line costs the most?
- **PostgreSQL.** Use `backup.sh` with the database of Module 3, with `TEST_DB` for the proof.
- **Two servers.** Put a second web server into the `netlab` and share the visitors between them with nftables or nginx.
- **Every minute counts.** How could you lose only five minutes of data instead of 24 hours? You will find the answer in Module 12.

## What is in this folder

| | |
|---|---|
| `linux-gym/` | 24 tasks with a referee |
| `practice-host/` | The server `shop-1` in a container, with all its mistakes |
| `netlab/` | Seven computers and eight faults on your laptop |
| `ops-kit/` | audit, harden, backup, health, logreport, alert, install, and the units |
| `make_logs.py` | A web log for a busy day |
| `aws/network.yaml` | The network with router and private server |
| `tests/` | 49 tests |

```bash
pip install -r requirements.txt
python -m pytest -q                          # without sudo the network tests are skipped
python3 make_logs.py access.log && ./ops-kit/logreport.sh access.log
```

Next: [the quiz](../quiz.md), then [Module 10](../../10-docker-kubernetes/README.md).
