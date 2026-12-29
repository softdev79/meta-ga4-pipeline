# Lesson 9.4: A program that stays alive

*Reading: 10 minutes. You need: lessons 9.1 and 9.3.*

"How was the shop started?" you ask. Harish thinks. "Somebody logged in and typed `python3 shop.py &`. When the power went out in May, the shop was away for a day, because nobody knew this."

A program that a person started in a terminal is on loan. The terminal closes, the server restarts, the program crashes: gone.

## Processes

Each running program is a **process** with a number, the PID.

```bash
ps aux --sort=-%cpu | head -5     # who works the most?
pgrep -af shop                    # find it by name
kill 635                          # "please stop"
kill -9 635                       # "stop." No goodbye
```

`kill` is more polite than it sounds. It sends a message: finish what you are doing, then go. A good program closes its files and answers the last customer. `kill -9` takes the chair away. Use it only if the first one did not help, and if you know what is lying on the table.

## The caretaker

On nearly every Linux there is a caretaker with the number 1: **systemd**. It starts everything at boot, watches, and starts again what has fallen over. You give it a small file:

```ini
[Unit]
Description=Meridian shop
After=network-online.target

[Service]
EnvironmentFile=/srv/shop/shop.env
ExecStart=/usr/bin/python3 /srv/shop/shop.py
Restart=on-failure
RestartSec=2

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload           # read the files again
sudo systemctl enable --now shop       # now, and at each start
```

Then we crash it on purpose. Our little shop has an address for that:

```text
$ curl localhost:8000/crash; sleep 4; curl localhost:8000
12000 orders

$ journalctl -u shop -o cat | tail
shop.service: Main process exited, code=exited, status=1/FAILURE
shop.service: Scheduled restart job, restart counter is at 1.
Started shop.service - Meridian shop.
shop listens on port 8000 with /srv/shop/shop.db
```

Nobody was woken up. Two seconds, and the shop was there again.

But not for ever: if it crashes five times within a minute, systemd stops trying (`StartLimitBurst=5`). It is right. A program that dies each time has a problem that no restart can solve. Then a person must come.

## Where are the logs?

There is no log file any more. The program simply prints, and systemd collects it, with time and name:

```bash
journalctl -u shop -f                  # watch live
journalctl -u shop --since "10 min ago"
journalctl -u shop -p err              # only problems
```

One thing to check on every server: do the logs survive a restart, and do they have a limit? If not, you lose them exactly when you need them, or they fill the disk.

## Build a fence around it

If a stranger takes over the shop, how far do they get? With eight lines: not far.

```ini
DynamicUser=yes                         # an own user, only while it runs
ProtectSystem=strict                    # may not write anywhere
ProtectHome=yes                         # does not see the home folders
PrivateTmp=yes                          # has its own /tmp
NoNewPrivileges=yes                     # can never become root
MemoryMax=200M                          # cannot eat the memory of others
CapabilityBoundingSet=                  # none of the special powers of root
SystemCallFilter=@system-service        # only what normal services ask the system for
```

systemd even gives marks. 10 is an open barn, 0 is a safe:

![Exposure of services](../images/exposure.png)

```text
$ systemd-analyze security shop | tail -1
→ Overall exposure level for shop.service: 3.5 OK :-)
```

The first six lines are easy and nearly never break anything. But look at the marks: they only bring you from 9.6 to 8.1. The last two bring you to 4.3. A mark is not everything, though: writing nowhere and being nobody already stops most thieves. Add the lines one at a time, and check in between if the program still works.

## What is it doing?

A program hangs, and the log is silent. Then you look from outside:

| Question | Command |
|---|---|
| Which files and connections has it open? | `lsof -p PID` |
| What is it asking the system for right now? | `strace -p PID` |
| Is it waiting or working? | `top`, column S: `R` works, `S` waits, `D` waits for the disk |

Most of the time it waits for something that does not answer. That brings us to the network.

## Try it

Write a service file for a program that you have built in this course, for example the backend of Module 3. There is one to compare with in `03-platform-backend/project/aws/backend.yaml` (look for `/etc/systemd/system`). Which mark does yours get, and with which lines do you get it under 5?

## What goes wrong

- **`enable` without `--now`, or the other way round.** `enable` is for the next start, `start` is for now. You need both.
- **`Restart=always` hides a problem.** It crashes every 20 minutes and nobody sees it. Look at the counter.
- **You have forgotten `daemon-reload`.** You change the file, and nothing happens. systemd tells you so, in small letters.

## Remember

- What must keep running belongs to systemd, not into a terminal.
- Restart it after a crash, but not without end.
- Eight lines build a fence around a program.

## Check yourself

**1. What is the difference between `kill` and `kill -9`?**

<details>
<summary>Answer</summary>

`kill` asks the program to stop, so it can finish its work. `-9` ends it at once, without any chance to clean up.

</details>

**2. Why does systemd stop starting a program after five crashes?**

<details>
<summary>Answer</summary>

A program that dies again and again has a problem that a restart cannot solve. It would only waste power and fill the logs.

</details>

**3. What does `ProtectSystem=strict` do for you?**

<details>
<summary>Answer</summary>

The program cannot write anywhere in the system, except for folders that you allow. Somebody who takes it over cannot change other programs.

</details>

Next: [Lesson 9.5, Addresses and ways](05-addresses-and-ways.md)
