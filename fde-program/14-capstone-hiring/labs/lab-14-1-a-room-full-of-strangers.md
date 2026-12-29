# Lab 14.1: A room full of strangers

| | |
|---|---|
| **Time** | 2 hours |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | Python, lessons 14.1 and 14.2 |
| **You learn** | To find the problem behind the mail |

This lab is the Monday morning of your capstone. It counts.

## Step 1: Choose your client

```bash
cd fde-program/fde-lab
python -m fdelab list
```

Kestrel (parcels), Sahyadri (hospitals) or Bluepeak (car insurance). Use only one now. You can take the other two later, for practice before interviews.

> [!WARNING]
> Do not read the files in `scenarios/`, and do not run `teach`. They contain the hidden cards.

## Step 2: Ten minutes before the door

```bash
python -m fdelab play kestrel
```

Type `/brief`, read the mail, `/people`, and then stop. Write on paper:

- What is the solution in this mail? What could be the problem?
- Whom do you ask first? (A hint from Module 1: not only the boss.)
- Three questions for each person, open ones, that do not begin with "Do you" or "Is it"

## Step 3: Act 1, discovery

Talk. Each question costs three minutes of somebody's time, and everybody has only 18 to 24 minutes. So:

- ask how something was done *the last time*, not how it is done "usually"
- ask to *see* it
- ask what it costs, how often it happens, who decides, who could stop it
- and as the last question to everybody: "What else should I have asked?"

`/notes` shows what you know. Two people will tell you things that do not fit together. Find these places.

## Step 4: The data

```text
kestrel> /data
```

You get files in `runs/`. Stop the game with `/quit`. It is saved. Now take an hour with SQL, a spreadsheet or Python, and answer the three questions that `/data` shows you.

Before you calculate: look for doubled lines, missing values and impossible times. Somebody has told you about one of these.

## Step 5: Act 2 and act 3

`python -m fdelab play kestrel` goes on where you were. `/next` brings you into the design. Something will change in the middle. Then you defend your proposal in front of people who are not easy.

## Step 6: The report

```bash
python -m fdelab report kestrel
```

You get points out of 100, and a list of what you did not find out. Read it slowly. **Everything that is missing there, you may use from now on.** On a real Monday you would have to live without it.

## Step 7: Half a page

Write the confirmation for the client, now, while it is warm:

> I understood this: … The number that should change: from … to … . This is not part of it: … . Please tell me by tomorrow at ten if I am wrong.

## You are finished when

- [ ] The report is saved in your capstone folder
- [ ] You can say the real problem in one sentence, and it is not the one from the mail
- [ ] The half page has a number in it

## If something does not work

| What you see | What to do |
|---|---|
| The person says that they do not understand | One question at a time, with the concrete word: "address", "reminder", "photo" |
| Somebody has no more time | That is how it is. Others know a part of it, too |
| You want to start again | `play NAME --new`. But be honest in your report: second try |

Next: [Lab 14.2, One thin line](lab-14-2-one-thin-line.md)
