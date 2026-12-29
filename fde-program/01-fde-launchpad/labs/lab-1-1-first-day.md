# Lab 1.1: Your first day at Meridian

| | |
|---|---|
| **Time** | 90 minutes: 60 for the game, 30 for the papers |
| **Cost** | 0. Everything runs on your computer |
| **You need** | Python 3.11 or newer, a sheet of paper |
| **You learn** | To ask good questions, to notice contradictions, to defend a plan |

You arrive at Meridian. Four people have a little time for you. Each question costs three minutes of somebody's time, so you cannot ask everything.

## Step 1: Start the game

```bash
cd fde-program/fde-lab
python -m fdelab play meridian-legacy
```

```text
The locked room
Meridian Retail

E-mail from Priya Raman, VP Operations:
"Welcome to Meridian! In one sentence: I cannot see my own orders. I get an Excel sheet once a day, and by
then it is old. I want one screen with all orders of our three warehouses. All the data is in the old system,
Harish will give you access. Can you show me something on Friday? Priya"

==== ACT 1: DISCOVERY ====
Find out what is really going on. Every question costs 3 minutes of somebody's time.

  priya    Priya Raman, VP Operations, your sponsor   (24 minutes left)
  harish   Harish Iyer, Head of Infrastructure, owns the old database   (27 minutes left)
  arjun    Arjun Mehta, Warehouse Operations Manager   (27 minutes left)
  meera    Meera Nair, Information Security and Compliance   (21 minutes left)
```

Type a question and press Enter. These words help you:

| Command | What it does |
|---|---|
| `/talk arjun` | go to another person |
| `/notes` | what you have found out |
| `/data` | the file that they gave you, and three questions about it |
| `/brief` | read the e-mail again |
| `/next` | you know enough, go to the design |
| `/quit` | save and stop. The same command continues later |

## Step 2: Prepare three questions for each person

Do this **before** you type. Take the table from [lesson 1.2](../lessons/02-ask-before-you-build.md) and write on paper what you want to know from Priya, Harish, Arjun and Meera. People answer questions about yesterday better than questions about their wishes.

## Step 3: Ask, look, compare

Talk to all four. Look into the data with `/data`; the file is saved as a CSV that you can open with Excel or with Python. At least two people will tell you things that do not fit together. Find them.

Then go on with `/next`. In act 2 you write the problem in one sentence and decide five things. In act 3 the people who pay ask you hard questions. Answer in your own words, two or three sentences each.

## Step 4: Read your report

```bash
python -m fdelab report meridian-legacy
```

You see your points and what you missed. After that, `python -m fdelab teach meridian-legacy` shows everything a teacher would know: every fact, every good question, every model answer. Do not read it before you have played twice.

## Step 5: Write your site survey

Copy [templates/site-survey.md](../templates/site-survey.md) and fill it with what you found out. If a box stays empty, that is a result too: you know now what to ask tomorrow.

## You are finished when

- [ ] you have a report with 60 points or more
- [ ] you can say Priya's problem in one sentence with a number in it
- [ ] your site survey has no more than two empty boxes

## If something does not work

| What you see | What to do |
|---|---|
| `No module named fdelab` | You are in the wrong folder. Go to `fde-program/fde-lab` |
| `python: command not found` | Use `python3`, or install Python as shown in [the toolchain page](../../00-start-here/01-toolchain.md) |
| The person answers "That is not my area" | Your question fits somebody else. Ask who would know |
| You want to begin again | Add `--new` to the play command |

## Clean up

Nothing to do. Your answers are in `fde-lab/runs/`, and Git ignores that folder.
