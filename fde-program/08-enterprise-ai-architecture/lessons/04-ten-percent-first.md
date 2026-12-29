# Lesson 8.4: Ten percent first

*Reading: 9 minutes. You need: lesson 8.3.*

mini-2 has 100 percent in the exam. So, switch over? In the mines of the past, people took a small bird with them. If the air was bad, the bird noticed it first, and there was still time to go back up. The bird was a **canary**.

An exam has 40 questions. Customers have thousands. You want to find out if the air is good, and not with everybody at once.

## Four steps

![From the exam to everybody](../images/rollout.png)

```bash
python -m gateway eval mini-2               # 1. the exam
python -m gateway canary copilot mini-2 10  # 2. ten percent
python -m gateway promote copilot           # 3. everybody
python -m gateway rollback copilot          # 4. or back
```

```text
10% of the people who use copilot now get mini-2, the others stay on mini-1.
```

None of these commands starts a program again. They change one word in the settings. That is why the way back takes **one second**, and at half past two in the night you do not have to be brave.

![The fleet: half of the copilot runs on the new version](../images/screen-fleet.jpg)

## Always the same ten percent

Who belongs to the ten percent? Not a dice for each question. Then Kavya would get a short answer at 10:00, a long one at 10:01, and a short one again. She would say: "The thing is confused."

We calculate it from the person: a hash of feature, version and conversation, from 0 to 999. Below 100 means the new version. **The same person always gets the same version.** And because the name of the new version is part of it, next time *other* people are the birds.

## What do you look at?

After an hour you compare both groups:

| | Look at | Why |
|---|---|---|
| Technology | errors, time, cost | you see it after minutes |
| People | thumbs down, "ask a person", questions asked twice | after hours or days |
| Business | orders, refunds, calls | after weeks |

The first line the machine can watch alone. The second is the important one: an answer can arrive in 100 milliseconds and be nonsense.

And **how long?** Not "until Friday", but until enough people have seen it. If one in twenty answers was bad before, and you have looked at 30, you know nothing. For 300 you begin to see something.

## At three in the morning

Nobody looks at a dashboard at three. So the gateway does it itself. If more than one of ten of the last calls of the new version fail (and there were at least 20), it goes back without asking:

```bash
python -m gateway traffic --break mini-2 --seconds 12 --feature copilot
```

```text
  event: automatic_rollback copilot mini-2 3 of the last calls failed
  156 cached, 61 answered, 35 ThrottlingException, 3 rescued by plan B
```

Three customers had a problem, and all three got their answer from plan B. In the morning you find one line in the log. (35 times the limit per minute said "too fast". Our practice crowd is impatient.)

Notice what the machine may do: go **back**, alone, any time. Go **forward**: only a person. This is a good rule for all automation.

## Three things have versions

You say "the new model". But the answer depends on three things, and each can go wrong:

1. **the model**
2. **the prompt**
3. **the knowledge**: the documents and the search index

If you change all three on the same day and the answers get worse, you will search for a long time. **One at a time.** In every log line we write which model and which prompt were used.

## Try it

You want to change the prompt of the copilot. Make the same plan: what is the exam, who are the ten percent, what do you look at, for how long, and who says yes?

## What goes wrong

- **Ten percent of the *colleagues* as birds.** They are nice, they ask other questions, and they forgive.
- **The canary is forgotten.** For five months 10 percent run on a version that nobody looks after. Write down the date on which it ends.
- **"Rollback" was never tried.** Do it once in calm weather, for practice.

## Remember

- Exam, ten percent, everybody. And a way back in one second.
- The same person always gets the same version.
- A machine may go back alone. Only a person goes forward.

## Check yourself

**1. Why do we not throw dice for each question?**

<details>
<summary>Answer</summary>

One person would get answers from both versions in turn, and it would seem confused. Also, you could not compare the groups.

</details>

**2. The new version has no errors and is faster. Are you finished?**

<details>
<summary>Answer</summary>

No. Fast nonsense also has no errors. Look at what people do: thumbs down, asked again, called a person.

</details>

**3. Why does a rollback take only a second?**

<details>
<summary>Answer</summary>

The version is one word in the settings, and the gateway reads them again by itself. No program is built or started.

</details>

Next: [Lesson 8.5, The same question twice](05-the-same-question-twice.md)
