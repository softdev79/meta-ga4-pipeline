# Lab 14.6: Shop window and practice

| | |
|---|---|
| **Time** | 10 hours over two weeks |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | Your capstone, your journal, lessons 14.7 and 14.8, a friend |
| **You learn** | To show what you can do, in writing and aloud |

## Part A: The shop window

### Step 1: Three projects

Capstone, Meridian, something of your own. For each: README with the [template](../templates/project-readme.md). Then test it: a stranger looks at the page for 30 seconds, you close it, and they say what it is and for whom. If they cannot: the first line.

### Step 2: Clean before you publish

```bash
cd fde-program/13-security-incident-response/project/scan
./scan.sh secrets
```

For your own repository, use the command of lab 13.5 step 4 with its folder. No key, no name of a real person, no data of a client.

### Step 3: The case study

Two pages about the capstone with the [template](../templates/case-study.md). Read [the example](../templates/examples/case-study-meridian.md) for the tone. "What did not work" is not allowed to be empty.

### Step 4: Three lines for the CV

What for whom, effect with a number, how I know it. Cross out each word that also fits another person's CV.

## Part B: The conversation

### Step 5: Where do you stand?

```bash
cd fde-program/14-capstone-hiring/project
python -m interview
```

Eight questions from the whole program. Speak your answer aloud, *then* type its main points. In the end:

```bash
python -m interview progress
```

### Step 6: Ten days, twenty minutes each

| Day | Do |
|---|---|
| 1, 2 | Your two weakest modules: `python -m interview --module N --module M --questions 5` |
| 3 | `python -m interview weak` |
| 4 | Six stories with the [template](../templates/star-stories.md). In key words |
| 5 | `--module 14`, all aloud |
| 6 | With a friend: `python -m interview sheet --module 14`, 30 minutes |
| 7 | One case of the Lab that you do not know yet |
| 8 | Design round: a question from Module 7 at a whiteboard, 40 minutes, aloud |
| 9 | With a friend, a whole interview: 60 seconds, two stories, one case |
| 10 | `weak`, and then a free evening |

If you like to read on paper: [the interview book](../handbook/interview-book.pdf) has all 109 questions with answers.

### Step 7: Applications

Make a table: company, role, date, person, next step, what I learned. Ten good applications per week. "Good" means: the first two sentences could be sent only to *this* company.

## You are finished when

- [ ] Three projects that a stranger understands in 30 seconds
- [ ] A case study with a mistake in it
- [ ] Six stories that are yours
- [ ] Two practice interviews with real people
- [ ] The first ten applications are out

You have finished the labs. If the capstone is not handed in yet: [here is the task](../project/README.md).
