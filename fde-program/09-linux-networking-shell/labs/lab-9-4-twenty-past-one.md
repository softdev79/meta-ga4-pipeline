# Lab 9.4: Twenty past one

| | |
|---|---|
| **Time** | 2 hours |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | The practice server from lab 9.2 with the shop running, lessons 9.8 and 9.9 |
| **You learn** | A backup that proves itself, a clock that catches up, and an alarm that somebody hears |

## Step 1: By hand first

In the practice server:

```bash
cd /kit/ops-kit
./backup.sh run --db /srv/shop/shop.db --to /tmp/backups --keep 3
./backup.sh list --to /tmp/backups
```

```text
INFO  wrote and tested /tmp/backups/backup-20261229T092255Z.db.gz (64K, 12000 rows)

state          size  file
good            64K  /tmp/backups/backup-20261229T092255Z.db.gz
```

Do it four times. How many are there at the end? Which one was deleted, and *when*, before or after the new one?

## Step 2: The only proof

```bash
F=$(ls /tmp/backups/*.gz | tail -1)
./backup.sh restore $F --db /tmp/new-shop.db
./backup.sh restore $F --db /tmp/new-shop.db
```

```text
orders 12000
ERROR /tmp/new-shop.db exists already. Restore to a new name, look at it, and then change the names.
```

Why is the second answer a kind one?

## Step 3: One byte

```bash
printf x | dd of=$F bs=1 seek=100 conv=notrunc
./backup.sh list --to /tmp/backups
./backup.sh restore $F --db /tmp/third.db
```

```text
DAMAGED         64K  /tmp/backups/backup-20261229T092255Z.db.gz
ERROR … is damaged. Take another one.
```

## Step 4: Give it to the clock

```bash
BACKUP_DB=/srv/shop/shop.db HEALTH_OPTIONS="--url http://127.0.0.1:8000/" ./install.sh
```

```text
NEXT                           LEFT UNIT                  ACTIVATES
Tue 2026-12-29 09:23:56 UTC 1min 0s meridian-health.timer meridian-health.service
Tue 2026-12-29 19:51:22 UTC     10h meridian-backup.timer meridian-backup.service
```

19:51 UTC, and we said 01:20 Indian time with up to ten minutes of chance. Calculate if it is right.

Read `/etc/systemd/system/meridian-backup.service`. As which user does it run? What may it write to?

## Step 5: Is everything well?

```bash
systemctl start meridian-health; journalctl -u meridian-health -o cat | tail -6
```

```text
ok    url       http://127.0.0.1:8000/ answered in 0.001317 s
ok    disk      / is 57% full
ok    memory    4% in use
ok    backup    backup-20261229T092255Z.db.gz
```

## Step 6: And now?

```bash
systemctl stop shop
systemctl start meridian-health
journalctl -t meridian-alert -o cat | tail
```

```text
BAD   url       http://127.0.0.1:8000/ answered with nothing
…
Look at it:  systemctl status meridian-health.service
```

Here the message ends in the log. In lab 9.5 it goes to your phone. Start the shop again.

Then the silent case: `systemctl stop meridian-backup.timer`. Who notices this, and when? To see it today, make the backups older: `touch -d "2 days ago" /var/backups/meridian/*.gz`, and start the health check.

## Step 7: Your own script

Write `disk-report.sh`: it prints the five largest folders below a given folder and ends with 1 if the disk is more than N percent full. It must have:

- [ ] `set -Eeuo pipefail` and help if somebody calls it without a word
- [ ] a lock, so that it never runs twice
- [ ] messages on exit 2, data on exit 1
- [ ] no complaint from `shellcheck`

Then give it a timer, every hour, and `OnFailure=` with our alert.

And your import from Module 2? You promised it a message when the exit code is not 0. Write its `.service` and `.timer` now.

## You are finished when

- [ ] you have restored a backup and counted the rows
- [ ] a stopped shop and a missing backup both raise an alert
- [ ] your own script runs from a timer

## If something does not work

| What you see | What to do |
|---|---|
| `Please install "sqlite3" first` | You are on your own computer, not in the practice server |
| Start of `meridian-backup` fails with `unable to open database` | The user `meridian` cannot read your database. Look at its rights, not at the script |
| `Job … failed` in step 6 | That is right. The health check reports a problem with its exit code |

## Clean up

`exit` and `./practice-host/up.sh down`

Next: [Lab 9.5, A real network](lab-9-5-a-real-network.md)
