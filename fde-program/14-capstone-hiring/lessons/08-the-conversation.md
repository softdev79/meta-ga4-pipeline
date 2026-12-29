# Lesson 14.8: The conversation

*Reading: 11 minutes. You need: your journal, a friend.*

"Tell me about a time when a client was unhappy with you."

You know the answer. You have even written it down, in week 34. But your head is empty, and you hear yourself say: "I am a good communicator."

An interview is a skill like any other. You can practise it, and nearly nobody does.

## What they ask an FDE

Every company does it a bit differently. These rounds come up often:

| Round | They want to see | You practise with |
|---|---|---|
| **The first call** | Can you speak clearly? Do you know what this job is? | the 60 seconds, "why FDE?" |
| **Programming** | Clean, tested code for a normal task | small tasks aloud, Modules 2 and 3 |
| **Take-home or pair work** | How you work with a strange system | your capstone was exactly that |
| **System design** | Do you ask first? Do you know the price of a decision? | Module 7, `--module 7 --module 8` |
| **The case** | "An airline loses suitcases. What do you do?" | the three clients of the Lab |
| **The stories** | How you behave when it gets difficult | this lesson |

The case is the special thing about FDE interviews. There is no right solution. They watch whether you ask before you answer.

## Stories with four corners

For the stories there is an old form, **STAR**: Situation, Task, Action, Result. Two sentences for the situation, one for the task. The longest part is what *you* did. Then the result, with a number if there is one. And a fifth corner that many forget: *what I do differently since then*.

![A story with four corners](../images/star.png)

You do not need forty stories. You need **six good ones** that fit many questions:

1. A client (or friend, or teammate) wanted something else than what they needed
2. Something broke, and I repaired it under pressure
3. A mistake that was mine
4. Somebody did not agree with me
5. I had to learn something quickly
6. I am proud of it

Your journal is full of them. Write each one down in five sentences ([template](../templates/star-stories.md), [examples](../templates/examples/star-stories.md)). Then never read it aloud again, only the key words. A story learned by heart sounds like one.

**And it has to be yours.** Our examples show the form. If you tell *our* story of the 124 false alarms as your own, the second question comes: "Which files were it?" A borrowed story breaks at the second question. You have worked for 17 months. You have your own.

"But I have no work experience." You have simulated clients, classmates, a red team, a night with a broken cluster. Say "in my practice project" and tell it. Nobody expects a fresher to have saved a bank.

## The case, in six steps

"A chain of cinemas wants AI. What do you do?"

1. **Breathe. Repeat.** "So they have asked for AI. Do we know what it should be good for?"
2. **Ask.** Three to five questions. Who is suffering? How often? What happens today? What does it cost?
3. **Say what you assume.** "I assume that it is about empty halls on weekdays."
4. **Choose the smallest thing**, and say what you leave out
5. **Think of what can go wrong.** Data, people, rights
6. **How would we notice after two weeks that it helps?**

Think aloud. A silent genius cannot be hired, because nobody knows what they were thinking.

## Practise

Your trainer has 109 questions from all modules, with good answers and with the question that comes back:

```bash
python -m interview --module 5 --questions 5
```

```text
Question 1 of 5   (hard, module 5: Answers from documents: RAG)

  How do you cut documents into pieces for the search?
  > ...
  missing  the title goes with every piece
  missing  measured, not believed
  tip      Only 22 words. Say why, and give an example.
```

It only looks for words. It cannot hear whether you are convincing. So: a week with the program, then with people. `python -m interview sheet` prints pages for a friend who plays the interviewer. Speak **aloud**. An answer in the head is always brilliant.

You will also notice what you do *not* know. That is the most useful result: `python -m interview weak` asks it again.

## Your questions

At the end they say: "Do you have any questions?" "No" is the worst answer. Three good ones:

- "What did your last FDE do in the first month?"
- "What happens at your clients after the pilot?"
- "What makes people leave this team?"

You are also choosing. Listen to how they speak about their clients. And if you are told that you should pay money for a job: leave.

## When you do not know it

"I have never used Kafka. I know what it is for, I have worked with SQS and with Redis streams. Shall I say how I would approach it?" That is a good answer. And with the salary question: find out beforehand what is usual (ask people who work there, look at several sources), and name a range that you can explain.

## The no

You will get rejections. Many good people need dozens of applications. Mostly you will not learn the reason, and often it has nothing to do with you. Write down after each talk which question surprised you, practise it, go on. The people who get a job are not those who never fail, but those who are still there at number 31.

## Try it

Say your 60 seconds aloud, now, and record it. Listen. Does it begin with a person, a problem, or with "I am"?

## What goes wrong

- **Answering at once.** In the case, the first two minutes belong to your questions.
- **"We" all the time.** They want to hire you, not the group.
- **Bad words about others.** The old boss, the stupid client. They think: soon he will talk about us like that.

## Remember

- Six stories, all of them yours.
- In the case, ask first, and think aloud.
- An answer that was never spoken is not practised.

## Check yourself

**1. "What is your greatest weakness?" What do you say?**

<details>
<summary>Answer</summary>

A real one that is not deadly, and what you do about it. "I begin to build too early. Since the capstone I make myself write the half page first." Not: "I am too perfect."

</details>

**2. In the design round you notice after ten minutes that your idea does not work. What now?**

<details>
<summary>Answer</summary>

Say it: "This breaks at 2,000 requests, I would change it." To notice it yourself and to correct it is one of the best things that can happen in this round.

</details>

**3. They ask for a story about a difficult client. You have only simulated ones.**

<details>
<summary>Answer</summary>

Say so in one sentence and tell it, or take a difficult person from real life: a teacher, an uncle, a customer in your parents' shop. The behaviour counts.

</details>

Next: [Lesson 14.9, The first ninety days](09-the-first-ninety-days.md)
