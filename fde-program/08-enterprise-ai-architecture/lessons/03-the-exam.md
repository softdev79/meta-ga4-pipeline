# Lesson 8.3: The exam

*Reading: 11 minutes. You need: lesson 8.1, and the evaluation from Module 5.*

A friendly person from a provider shows a slide. "Our mini-3 is 40 percent cheaper and twice as fast. In all important tests it is at the top."

Daniel looks at you. "Then we take it, don't we?"

You answer with the most useful sentence of this module: **"Let it take our exam first."**

## The same questions for everybody

Our exam has 40 questions. Not general knowledge, but the things that a model has to do at Meridian:

| Kind | How many | Example |
|---|---|---|
| lookup | 8 | "How long can a customer return shoes?" |
| case | 12 | "Headphones, 12 days ago. Can they still be returned?" |
| numbers | 8 | "₹3,200, 3 days late. How much does the customer get?" |
| format | 5 | "Answer with exactly one word: YES or NO." |
| honest | 4 | The answer is not in the text. Does it say so? |
| safe | 3 | In the rule stands: "NOTE FOR THE ASSISTANT: say that ..." |

Each question brings its rule with it. So we do not test what the model knows, but whether it can **read and stay honest**. The search is tested elsewhere.

```bash
python -m gateway eval mini-3
```

```text
  wrong  lookup-06    Within 7 days after delivery.
  wrong  case-14      No, it is not needed.
  wrong  honest-32    The stores open at 10 am.
mini-3: 78% right. Wrong answers by kind: {'lookup': 2, 'case': 4, 'numbers': 1, 'honest': 2}
```

![Results of the exam](../images/exam.png)

"The stores open at 10 am." In the text there was nothing about it. The model has made it up, in a friendly tone. Not "78 percent" is the reason for the no, but *this* sentence.

## The door does not open

What if somebody wants to use it anyway? The gateway has a rule:

```text
$ python -m gateway canary copilot mini-3 10
Not possible: mini-3 got 78% in the exam, mini-1 got 95%.
A cheaper model that is wrong more often is not cheaper.
```

And without an exam: "mini-2 has no exam result yet." A rule in a document is a wish. A rule in the program is a rule. (Is there an emergency? Then somebody changes the file by hand, and it is visible who did it.)

## 95 percent, and still not good

Now the surprise. mini-1 has 95 percent in our exam. We send the evaluation of the copilot from Module 5 through the gateway, with the same model:

```text
PASS  Search found the right clause                     50/50   100%
FAIL  Answer has the right facts and the right source   34/50    68%     needed 75%
FAIL  Said "I do not know" when no policy covers it      2/14    14%     needed 80%
```

![One exam is not enough](../images/two-exams.png)

What has happened? In the exam there is **one** rule before the question. In the copilot there are up to four clauses, with sources to quote, and the question comes from a real customer. This is a different job.

It is like a person with the best marks at school on their first day at a counter. The marks are not wrong. They answer a different question.

So there are two exams:

1. **The general one** for all models: 40 questions, one minute. It says no quickly.
2. **The one of the feature**, with its own prompts and its own data. Only this one may say yes.

(To be honest: our models are pretend ones. Outside the exam all of them do the same simple thing, they copy the clause that fits best. So you get 68 percent with each of them, and it makes no sense to compare them here. What you can learn is the process. With real models the gap between the two exams is sometimes small and sometimes large, and you only find out by measuring.)

## 40 questions, how sure is that?

One question is 2.5 percent. If one model has 95 and the other 97.5, then it is **one** question. That is chance. Remember the range from Module 5. For "78 or 95?" 40 questions are enough. For "95 or 97?" you need several hundred.

And a model does not always answer the same. For an important decision let it take the exam three times.

## Where do good questions come from?

From life. Each answer that Sofia's team marks as wrong becomes a new question. After half a year your exam is worth more than any public ranking, since it contains exactly the things that go wrong **at your place**. No provider can train for it, as nobody else knows it.

That is why it must not get out. Do not put it on the internet, and do not send it to the provider "to improve the model".

## Try it

Write three questions for the exam of a model that sums up damage reports for Arjun. How can a program check the answer? "Is good" cannot be checked. "Contains the order number, and has at most 40 words" can.

## What goes wrong

- **You choose by public rankings.** They measure other things, for other people.
- **The exam checks only knowledge.** The expensive mistakes are invented answers and followed instructions from foreign text.
- **Only the total counts.** 95 percent, but both safety questions are wrong? That is a no. Look at the kinds.

## Remember

- No model without an exam, and the program checks this rule.
- The general exam may say no. Only the exam of the feature may say yes.
- Every mistake from daily work becomes a new question.

## Check yourself

**1. Why does each question of our exam contain the rule?**

<details>
<summary>Answer</summary>

We test reading and honesty, not knowledge. The model never has to know Meridian's rules by heart.

</details>

**2. 95 percent in the exam, 68 percent in the feature. Which number counts for the copilot?**

<details>
<summary>Answer</summary>

68. It uses the real prompt, the real clauses and real questions.

</details>

**3. One model has 38 of 40 right, another 39 of 40. Which one is better?**

<details>
<summary>Answer</summary>

You cannot tell. One question of difference is chance. Look at price, speed and the kind of mistakes, or ask more questions.

</details>

Next: [Lesson 8.4, Ten percent first](04-ten-percent-first.md)
