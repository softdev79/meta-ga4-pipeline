# Lesson 9.8: Scripts for the night

*Reading: 11 minutes. You need: lessons 9.2 and 9.7.*

A script that you start by hand has a guardian: you. You see the error and press Ctrl+C. The script that runs at 01:20 in the night has nobody. It must look after itself.

Bash was built for people who sit in front of it. That is why its normal behaviour is: **an error? Never mind, next line.**

```bash
ls /nope | wc -l
echo "going on"
```

```text
ls: cannot access '/nope': No such file or directory
0
going on
```

Now imagine `cd /old-backups` instead, which fails, and as the next line `rm -rf *`.

## The first line

Each script begins like this:

```bash
#!/usr/bin/env bash
set -Eeuo pipefail
```

| | |
|---|---|
| `-e` | stop at the first error |
| `-u` | a variable that nobody has set is an error |
| `pipefail` | in `a \| b` the error of a counts, too |

What `-u` is worth, you see here. Somebody mistyped the name of the variable:

```text
without -u:   rm -rf /data/$foldr/*     becomes   rm -rf /data//*      done
with -u:      foldr: unbound variable                                  nothing happened
```

One letter. Companies have lost all their data with this line.

## Clean up behind you

A script that breaks off leaves half things behind: a temporary folder, half a file. A **trap** runs at the end, no matter how it ends:

```bash
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
```

And one more trick against half files: write under a different name and **rename at the end**. `mv` in the same folder happens at once or not at all. Whoever sees the file sees a finished one. You did the same in Module 2.

## Only one at a time

The backup starts every hour. Today it takes 70 minutes. Now two are running, both write into the same folder, both get slower, and in the evening there are nine.

```bash
exec 9>/run/lock/backup.lock
flock -n 9 || { echo "backup is already running" >&2; exit 1; }
```

If the script ends, even after a crash, the system opens the lock again by itself. (A file that you create and delete yourself does not do that.)

## Two mistakes from our own kitchen

We wrote the scripts of this module and tested them. Two bugs were especially instructive.

**The audit that stopped silently.** In it stood `find … | head -5`. `head` takes five lines and leaves. `find` still wants to write, nobody is listening, and it dies with the number 141. With `pipefail` this is an error, and the script stops, in the middle, *without a word*. With a handful of files nothing happens. With thousands it does.

**The script that killed itself.** `pkill -f cleanup` ends all programs that have "cleanup" in their command line. Our own script was called with this word, too.

What do we learn? Not "never use head". But: **test with a full server and not with an empty one.** And there is a program that knows hundreds of these traps:

```bash
shellcheck my-script.sh
```

It finds missing quotes, forgotten cases, words that do not mean what you think. Use it for each script, always. It is like a colleague who never gets tired of you.

## Talk to those who are not there

- **Usage in the first lines.** Whoever starts it without a word gets the help.
- **Time and level in front of each message**, and messages to exit 2, so that exit 1 stays clean for data.
- **End with a number that is not 0** if something went wrong. Without it nobody will ever hear of it.
- **`--help` and a dry run** for everything that deletes or changes.

## When no longer bash?

Bash is wonderful for connecting programs. It is bad at calculating, at lists, at JSON, and at anything you want to test well. A simple rule: **if you need an array in an array, or it becomes longer than about 150 lines, take Python.** Nobody has ever regretted it.

## Try it

```bash
printf 'cp $1 $2\nrm $1\n' > move.sh && shellcheck -s bash move.sh
```

What does it find? What happens with this script if the first file has a space in its name? And what if `cp` fails because the disk is full?

## What goes wrong

- **`set -e` does not catch everything.** In `if command`, in `a || b` and in `$(...)` inside of other commands errors get lost. It is a belt, no parachute.
- **`cd` without a check.** `cd "$folder" && rm …`, or better: whole paths.
- **The script works for you and not at night.** The timetable has another PATH, another folder, and no variables from your terminal.

## Remember

- `set -Eeuo pipefail` and `shellcheck`, always.
- Trap to clean up, lock against two at once, rename at the end.
- The exit code is the only thing that somebody reads at night.

## Check yourself

**1. What does `set -u` protect you from?**

<details>
<summary>Answer</summary>

From names of variables with typing mistakes and from forgotten values. Without it they become empty text, and `rm -rf "/data/$x"` means something quite different.

</details>

**2. Why is `flock` better than a file that you create and delete yourself?**

<details>
<summary>Answer</summary>

The system releases the lock when the script ends, also after a crash. A file of your own would stay, and the script would never run again.

</details>

**3. Your script works by hand, but not at 01:20. What is different?**

<details>
<summary>Answer</summary>

PATH, folder, user and environment variables. Write whole paths, and set in the script or in the service file what it needs.

</details>

Next: [Lesson 9.9, The clock and the copy](09-the-clock-and-the-copy.md)
