# Lab 9.1: The Linux gym

| | |
|---|---|
| **Time** | 4 hours, in portions of 30 minutes |
| **Cost** | 0 |
| **AWS services** | none (it also runs in CloudShell) |
| **You need** | A Linux terminal: Linux, WSL2 on Windows, or [CloudShell](../../00-start-here/03-aws-account.md). On a Mac use the practice server, see step 1. Lessons 9.1 to 9.3 |
| **You learn** | 24 small tasks that you will need every week: files, text, rights, programs, own scripts |

You do not learn to swim by reading. Here you get a copy of a messy server, tasks, and a referee that says at once if it is right. You cannot break anything: everything lies in one practice folder.

## Step 1: Start

```bash
cd fde-program/09-linux-networking-shell/project/linux-gym
./gym.sh start
cd ~/linux-gym
```

**On a Mac** some commands behave differently. Start the practice server of lab 9.2 (`practice-host/up.sh`) and work there: `/kit/linux-gym/gym.sh start`.

To save typing, make a short name for this terminal (with your path):

```bash
alias gym=~/code/fde-program/09-linux-networking-shell/project/linux-gym/gym.sh
```

## Step 2: The first task together

```bash
gym show
```

```text
How many files (not folders) are there below server/ ?  Write only the number to answers/1
```

Try it without a hint. Then, if you like: `gym hint`. And in the end:

```bash
find server -type f | wc -l > answers/1
gym check
```

```text
Right! Task 1 is done (1 of 24). Next: gym.sh show
```

That is all. `show`, think, try, `check`. If it is wrong, the referee says why:

```text
Not yet. answers/1 says "(there is no file answers/1 yet)". That is not right.
```

## Step 3: The five levels

| Level | Tasks | What it is about |
|---|---|---|
| 1 Find your way | 1 to 5 | find, sizes, tail, copy with rights, links |
| 2 Read and change text | 6 to 11 | grep, sort, uniq, sed, awk, jq, diff |
| 3 Rights | 12 to 15 | chmod, folders for a team, who left the door open |
| 4 Running programs | 16 to 20 | find and end programs, ports, read errors, two outputs |
| 5 Own scripts | 21 to 24 | arguments, exit codes, spaces in names, repairing |

`gym progress` shows where you are.

**How to learn the most:** ten minutes alone, then `hint`, ten more minutes, then `gym solution N`. If you had to look at the solution, do not copy it. Read it, close it, type it from your head. And do the task again tomorrow.

## Step 4: Your own sheet

Write down the ten commands that you have looked up more than once. By hand, on paper. In four weeks you will not need it any more.

## You are finished when

- [ ] `gym progress` shows 24 of 24
- [ ] you can explain each of your three scripts line by line
- [ ] `shellcheck my/*.sh` has nothing to complain about (in the practice server it is installed)

## If something does not work

| What you see | What to do |
|---|---|
| `Permission denied` at `./gym.sh` | `chmod +x gym.sh`, or `bash gym.sh start` |
| Task 10: `jq: command not found` | `sudo apt install jq`, on Amazon Linux `sudo dnf install jq` |
| Task 16: cruncher is not there | `gym show 16` starts it again |
| Everything is a mess | `gym reset`, then `gym start`. Your progress is gone, too |

## Clean up

`gym reset` deletes the practice folder and ends its programs. Save your scripts first: `cp -r my ~/my-scripts`.

Next: [Lab 9.2, The yellow note](lab-9-2-the-yellow-note.md)
