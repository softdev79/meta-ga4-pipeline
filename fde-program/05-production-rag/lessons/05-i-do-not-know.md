# Lesson 5.5: "I do not know"

*Reading: 10 minutes. You need: lesson 5.4.*

The old chatbot of Meridian answered every question. "Do you sell garden chairs?" "Of course! Our garden chairs …" Meridian does not sell garden chairs. After nine days Daniel pulled the plug.

For Sofia's team, "I do not know" costs two minutes. A wrong promise costs 3,400 rupees. So saying no is not a weakness of the machine. It is the most important thing it can do.

## Search always finds something

Ask for garden chairs, and the search gives you four clauses. It always does. *Best* does not mean *good*. The shoe rule is simply the least bad.

So you need a second number that does not only sort but judges. We call it **evidence**: how much of the question is covered by this clause? Between 0 and 1, and rare words count more.

```text
How many days does a customer have to return shoes?
  evidence 1.00  [returns 1.1] Clothing and shoes can be returned within 30 days ...

What is the most a support agent may refund?      (asked by somebody from the warehouse)
  evidence 0.41  [refunds 4.1] A person must approve every refund. ...
```

Under a limit we do not even ask the model. We say: "I could not find this in Meridian's policies."

## Where is the limit?

Too low: it talks nonsense. Too high: it says "I do not know" all day. Nobody can guess that number. So we try them all, on questions with known answers, `python -m copilot tune`:

```text
min_evidence   right  honest  average
        0.40     96%     71%      84%
        0.45     96%     86%      91%
        0.50     96%    100%      98%
        0.55     88%    100%      94%
        0.60     72%    100%      86%
```

![Too low and it lies, too high and it is silent](../images/tune.png)

0.50 is the best average. But who says that both are equally important? **That is not your decision.** Take the table to Sofia: "At 0.45 it answers a bit too much. At 0.60 you hear 'I do not know' for every fourth question. Where do you want it?" She has to live with it.

## The second no

With a real model there is a second lock. We tell it in the rules:

```text
3. If the clauses do not answer the question, reply with exactly one word: NOT_COVERED
```

A model reads better than our formula. It sees that a sentence about pressure cookers does not answer the question "Can I rent one?". So with a real model our limit is low, and only stops the hopeless questions.

## A no is a present

Every "I do not know" is written down. On Monday Sofia gets a list, `python -m copilot review`:

```text
# Copilot review: 20 questions
- Answered with a source: 13 (65%)
- Said "I do not know": 6
- Blocked: 1

## Not in any policy: ask the policy owners
- Do you offer a student discount? (2x)
```

Two people have asked for a student discount. There is no rule. Now somebody can make one. After three months this list was more valuable for Sofia than the copilot itself: **it shows where the company has no answer.**

## Try it

Ask five questions that Meridian's policies cannot answer. Make them difficult: use words that do stand in the policies. "Can a customer **rent** a pressure cooker?" How many does it catch? Look at the evidence with `--explain`.

## What goes wrong

- **"Without guarantee" under each answer.** Nobody reads that at four in the afternoon.
- **A percentage on the screen.** "87% sure." Of what? People do not know what to do with it. Show the source instead.
- **The limit was found with the test questions.** Then the number is too nice. That is the next lesson but one.

## Remember

- The best result is not automatically a good one.
- The limit is a business decision. Bring a table, not an opinion.
- Collect every "I do not know". The list is worth gold.

## Check yourself

**1. The search returns four clauses. Does that mean there is an answer?**

<details>
<summary>Answer</summary>

No. Search always returns the nearest ones, even if they are far away. You need a separate check if they really cover the question.

</details>

**2. Who decides about the limit, and what do you bring to the talk?**

<details>
<summary>Answer</summary>

The person who lives with the mistakes, here Sofia. You bring the table with both kinds of mistakes for each limit.

</details>

**3. Why do we not ask the model when the evidence is too low?**

<details>
<summary>Answer</summary>

It saves money and time, and a model that gets four wrong clauses is tempted to make an answer out of them.

</details>

Next: [Lesson 5.6, What the model gets to see](06-what-the-model-sees.md)
