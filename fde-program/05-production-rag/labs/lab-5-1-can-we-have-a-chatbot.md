# Lab 5.1: "Can we have a chatbot?"

| | |
|---|---|
| **Time** | 90 minutes: 60 for the talks, 30 for the page |
| **Cost** | 0. It runs on your computer and needs no account |
| **You need** | Python 3.11 or newer, paper. Lesson 5.1, and lesson 1.4 about good questions |
| **You learn** | To turn "we want AI" into a problem with a number |

You talk to Sofia, Daniel, Meera and Grace. They answer what you ask, and only that. Each question costs three minutes, and you have 60.

## Step 1: Prepare for ten minutes

Do not start the program yet. Write down:

- three questions for Sofia about **yesterday** ("Show me …", "How did you …")
- one question for each of the others
- your guess: what are the tickets about? You will look at it again at the end.

## Step 2: Talk

```bash
cd fde-program/fde-lab
python -m fdelab play meridian-copilot
```

```text
E-mail from Daniel Fernandes, CTO:
"You have done good work with the orders. Now something new: the board has seen a demo of an
AI assistant and wants one for customer support. ..."

Type a question.   /talk NAME   /notes   /data   /brief   /people   /next (I know enough)   /quit (saves)
```

Begin with `/talk sofia`. Two of the four tell different stories about the tickets. Find out who is right with `/data`: it writes 900 tickets into a CSV file in `runs/`. Open it in a spreadsheet, or in Python as in Module 1.

`/quit` saves. You can go on tomorrow.

## Step 3: Decide and defend

`/next` leads you to the design, and then into the room with the difficult questions. Answer in whole sentences, as you would speak.

## Step 4: Read the report

```bash
python -m fdelab report meridian-copilot
```

Look first at the facts that you did **not** find. Which question would have opened that door? Write it down, for your next real customer. If you have fewer than 60 points, play again with `--new`. The report stays honest: the second time is easier, and that is fine.

## Step 5: One page

Fill in the [PRD-lite](../templates/prd-lite.md). At most one page. Then compare with [ours](../templates/examples/prd-lite-copilot.md). Differences are no mistakes, but you should have a reason for each.

## You are finished when

- [ ] you know what share of the tickets is about refunds and returns, and from where you know it
- [ ] you have found out what Sofia's team is afraid of
- [ ] your page has a list of what version 1 does **not** do
- [ ] somebody who has never heard of Meridian understands your problem statement

## If something does not work

| What you see | What to do |
|---|---|
| "I do not know that" from everybody | Ask about one thing, in one sentence. "Tickets?" is too short, a paragraph is too long |
| Always short answers | Closed questions get short answers. Begin with *how*, *what* or *show me* |
| `No module named fdelab` | You are in the wrong folder. `cd fde-program/fde-lab` |

## Clean up

Nothing to do. Your answers are in `runs/` and do not go into Git.

Next: [Lab 5.2, Ask the book](lab-5-2-ask-the-book.md)
