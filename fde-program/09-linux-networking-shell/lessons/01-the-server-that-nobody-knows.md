# Lesson 9.1: The server that nobody knows

*Reading: 10 minutes. You need: a terminal. The [first steps](../../00-start-here/02-primer.md) are enough.*

Harish puts a yellow note on your desk. It says `shop-1` and an address.

"The person who set it up left in 2024. It works. Mostly. Next month you put everything into containers and then on AWS, so before that I would like to know what is on it. Be careful, it earns money."

That is the whole documentation. Welcome to the job. Every FDE stands in front of such a server sooner or later: no manual, no colleague, and it must not stop.

## First look, then touch

There is a rule for the first ten minutes: **only commands that read.** No restart, no update, no "I will just quickly". You make notes, and at the end you have a page that did not exist before.

Six questions, six commands:

| Question | Command |
|---|---|
| Who am I, and where? | `whoami; hostname; cat /etc/os-release` |
| How is it doing? | `uptime; free -h; df -h` |
| What is running? | `systemctl --type=service --state=running` |
| Who listens for others? | `ss -tlnp` |
| What starts by itself? | `systemctl list-timers; ls /etc/cron.d; crontab -l` |
| What did it complain about? | `journalctl -p err --since yesterday` |

On `shop-1` the fourth one looks like this:

```text
$ ss -tlnp
State  Recv-Q Send-Q Local Address:Port  Process
LISTEN 0      4096         0.0.0.0:22    users:(("sshd",pid=141,fd=3))
LISTEN 0      5            0.0.0.0:9000  users:(("python3",pid=136,fd=3))
```

Port 22 is the way in for administrators. But 9000? `0.0.0.0` means: open for **everybody**, not only for this computer. Who needs that?

```bash
systemctl status 136
```

A service with the name `old-share`, "Share some files for a minute". The minute began in 2023. It gives the folder with the shop and its database to anybody who asks. You have been on this server for four minutes.

## Everything is a tree

Linux has no C: and D:. There is one tree, and it begins at `/`. You only need seven branches:

![The seven branches](../images/tree.png)

If you look for a setting, begin in `/etc`. If the disk is full, begin in `/var`. If you want to know what a company has installed itself, look into `/srv`, `/opt` and `/usr/local`.

## Help is on board

You do not have to know commands by heart. Nobody does.

```bash
man ss            # the manual. Leave with q, search with /word
ss --help         # the short version
type ll           # what is behind this word?
```

And three keys save you hours: **Tab** completes names, **arrow up** brings back old commands, and **Ctrl+R** searches in them. If you type a long file name by hand, you do it wrong in two ways: slowly, and with a mistake.

## It answers with silence

A new thing for people who come from windows with buttons: if a command works, it says **nothing**. `cp a b` and then a new line. That is a yes.

And each command leaves a number behind, the **exit code**:

```bash
ls /srv/shop; echo $?     # 0   it worked
ls /nope;     echo $?     # 2   it did not
```

Zero is good, everything else is a problem. This little number is what holds together all automation in this module. A person reads texts, a machine reads the number.

## Your page

After ten minutes you write down: name, system, what runs and for whom, open ports, where the data is, when it is saved, who has access, and what surprised you. There is a [template](../templates/server-page.md). It sounds boring. But this page is the first thing that Harish has got about this server in two years.

## Try it

On your own computer or in [CloudShell](../../00-start-here/03-aws-account.md): answer the six questions. What starts by itself that you did not know about?

## What goes wrong

- **"I just restarted it quickly."** And now it is missing the thing that somebody once started by hand.
- **You work as root all the time.** One wrong space, and there is no question back.
- **You change something and do not write it down.** Now there are two people who know nothing: the one from 2024 and you.

## Remember

- For ten minutes only read. Then write one page.
- `ss -tlnp` shows who listens. `0.0.0.0` means everybody.
- Silence and exit code 0 mean yes.

## Check yourself

**1. A program listens on 127.0.0.1:8000, another one on 0.0.0.0:9000. What is the difference?**

<details>
<summary>Answer</summary>

The first one can only be reached from the server itself. The second one takes connections from all networks.

</details>

**2. The disk is full. In which folder do you look first?**

<details>
<summary>Answer</summary>

In `/var`: logs, databases and backups live there. `du -xh /var | sort -h | tail` shows the largest.

</details>

**3. A command prints nothing. Did it work?**

<details>
<summary>Answer</summary>

Probably yes. `echo $?` shows the exit code. 0 means that it worked.

</details>

Next: [Lesson 9.2, Text is everything](02-text-is-everything.md)
