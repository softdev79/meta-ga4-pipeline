# Lesson 9.9: The clock and the copy

*Reading: 10 minutes. You need: lessons 9.4 and 9.8.*

"Do we have backups?" you ask. "Of course," says Harish, "every night, for three years." "When did you last bring one back?"

It becomes quiet.

There is a sentence that is worth more than all tools: **nobody needs a backup. Everybody needs a restore.** A copy that was never tried is a hope.

## What a good copy does

![Backup, with proof](../images/backup.png)

```bash
./ops-kit/backup.sh run --db /srv/shop/shop.db --to /var/backups/meridian --keep 14
```

```text
INFO  wrote and tested /var/backups/meridian/backup-20261229T092255Z.db.gz (64K, 12000 rows)
```

"**Wrote and tested**", in less than a second for this small shop:

1. **Copied properly.** Not `cp`: the database is writing at this moment, and you could catch it in the middle of a sentence. Each database has its own tool (`.backup`, `pg_dump`).
2. **Unpacked and counted.** The new copy is restored, and the number of rows in each table compared. 12,000 before, 12,000 after.
3. **Sealed.** A checksum. If a single byte changes later, we notice it.
4. **Renamed only at the end.** So a half copy never looks like a whole one.
5. **The old ones deleted last.** If today's backup fails, the script never gets here, and the old ones stay.

Number five looks like a detail. Many scripts do it the other way round: first make room, then copy. Then one bad week is enough, and you have nothing.

We destroy one byte to see what happens:

```text
$ ./backup.sh list --to /var/backups/meridian
DAMAGED         64K  backup-20261229T092255Z.db.gz

$ ./backup.sh restore backup-20261229T092255Z.db.gz --db new.db
ERROR  ... is damaged. Take another one.
```

And if the target exists already? "Restore to a new name, look at it, and then change the names." In the worst hour of the year somebody is nervous. The tool must not let them overwrite the last good thing.

## 3, 2, 1

**Three** copies, in **two** different places, **one** of them far away. A copy on the same disk protects from a wrong command, but not from a broken disk. A copy in the same building does not protect from fire.

And today there is one more: **ransomware**. Somebody gets into the server, encrypts everything, and deletes the backups first. So our server on AWS may **add** backups to the bucket, but not read, change or delete them:

```yaml
- {Effect: Allow, Action: "s3:PutObject", Resource: "…/*"}
```

One word, and the thief with all rights on this server still cannot reach the old copies.

## The clock

```ini
[Timer]
OnCalendar=*-*-* 01:20 Asia/Kolkata
RandomizedDelaySec=10min
Persistent=true
```

This is a **systemd timer**. Its older brother is `cron`, one line in a table: `20 1 * * * /opt/backup.sh`. You find it on every old server, and you must be able to read it (minute, hour, day, month, weekday). For new things take the timer:

| | cron | timer |
|---|---|---|
| Was the server off at 01:20? | bad luck | `Persistent`: makes up for it |
| Where is the output? | in a mail that nobody reads | `journalctl -u meridian-backup` |
| Two at once? | possible | never |
| Rights, fence, alert on error | build it yourself | a line each |
| Time zone | that of the server | write it next to it |

Why 01:20 and not 00:00? Because at midnight everybody does something. And the random ten minutes keep 40 stores from knocking at the same second.

## Nobody tells you what did not happen

The most dangerous failure is silent. The backup breaks, and all is quiet, for weeks. So two things:

**If a job fails, somebody gets a message.** One line, and systemd does it:

```ini
OnFailure=meridian-alert@%n.service
```

**And if it does not start at all?** Then nothing can fail. So a second one watches: every five minutes `health.sh` asks if the shop answers, if the disk has room, and **whether there is a backup that is not older than 26 hours**.

```text
ok    url       http://127.0.0.1:8000/ answered in 0.001317 s
ok    disk      / is 57% full
ok    memory    4% in use
ok    backup    backup-20261229T092255Z.db.gz
```

You promised this in Module 2: the import of the orders ends with a number, and now somebody hears it.

## Try it

Think of the most important files in your life: photos, certificates, this course. How many copies, in how many places? When did you last open the copy? Do it today.

## What goes wrong

- **The backup contains the password file**, and lies open in a bucket. A copy is as secret as the original.
- **Copied, but only the database.** Settings, keys, pictures: could you set up everything again with it?
- **The alert goes to a mailbox of a person who has left.** Send a test alert, once a month.

## Remember

- Only a restore proves a backup. Do it automatically, each time.
- Copy first, delete last. The server may add, but not delete.
- Watch what did not happen, too.

## Check yourself

**1. Why does the script delete old backups only at the end?**

<details>
<summary>Answer</summary>

If the new one fails, the script stops before that, and the old ones remain.

</details>

**2. A thief has all rights on the server. Why are the backups in S3 still there?**

<details>
<summary>Answer</summary>

The role of the server may only add files. It can neither read nor delete the old ones, and versions keep even overwritten files.

</details>

**3. The timer was switched off by mistake. No job runs, so no job fails. Who notices it?**

<details>
<summary>Answer</summary>

The health check: it complains if the newest backup is older than 26 hours.

</details>

You have finished the lessons. Go on with the [labs](../labs/) and then the [project](../project/README.md).
