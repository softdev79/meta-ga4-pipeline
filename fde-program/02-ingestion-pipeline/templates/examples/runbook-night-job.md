# Runbook: the night job of the FDE team

*Example for Meridian. For the person who is called at three in the morning.*

## What it does, in two sentences

Every night at 02:17 it copies new and changed orders, stock, products and customers from the old database into the new one. Arjun's list at 08:00 is made from it.

## Is it healthy?

```bash
python -m meridian_ingest status
```

The newest line must be from tonight and say `succeeded`:

```text
run_id        started_at                 status     records_read  records_loaded  records_quarantined
------------  -------------------------  ---------  ------------  --------------  -------------------
8921fac66e70  2026-12-08T20:47:00+00:00  succeeded  20311         19902           409
```

The time is UTC. Add 5 hours and 30 minutes for India.

## It rang. What now?

| What you see | What it means | What you do | Can it wait until 9:00? |
|---|---|---|---|
| Exit code 2, `STOPPED: ... records are bad` | Something has changed in the old system. Nothing is lost | Send the output of `quarantine` to the FDE team | No. Call at 07:00, Arjun needs the list at 08:00 |
| `SQL Server refused the login` | The password was changed | Nothing. Do not try again, the account can get locked | Call Harish at 07:00 |
| `transient failure, will retry`, then an error | The old database does not answer | Is the server `MRDSQL01` running? Then start the job again | No, repair it now |
| Status `running`, but it started more than an hour ago | The machine was restarted | Start the job again | No, it takes one minute |
| E-mail "Meridian export missing" | The job did not run at all | Is this machine on? Start the job | No |

## Start it again

```bash
cd /opt/meridian && python -m meridian_ingest run
```

You can do this at any time and as often as you like. It goes on where it stopped, and nothing comes twice.

## Never do this

- Never delete the table `checkpoints`. The next run would read all orders since 2014.
- Never correct an order in the new database. Correct it in the old one, and it arrives in the next night.

## Who helps

| When | Who | Telephone |
|---|---|---|
| 07:00 to 20:00 | FDE team | on the wall in the server room |
| At night, only for "no list until 08:00" | Harish Iyer | on the wall in the server room |

Last tested by: Harish's team, without us in the room, on 11 December 2026
