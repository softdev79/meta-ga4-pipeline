# Lesson 8.2: When the model is away

*Reading: 9 minutes. You need: lesson 8.1.*

Tuesday, 14:20. The provider has a problem. On its status page everything is still green. Kavya types a question, and a little wheel turns, and turns.

The best model in the world is a service on the internet. Some hours per year it is away, slow, or says "too many requests". This is not bad luck, it is arithmetic.

## Plan B

In the settings each feature has a list: if the first one does not answer, try the next one. We break the model on purpose during practice traffic:

```bash
python -m gateway traffic --break mini-1 --seconds 8
```

```text
  event: all_models_failed summaries
  ...
  75 cached, 55 answered, 20 rescued by plan B, 10 ServiceUnavailableException
```

20 people have got their answer from the other model, and did not notice anything. The 10 errors all belong to *summaries*. Look into `features.json`: Arjun's feature has no plan B. Was it forgotten, or was it a decision? A damage report can wait an hour. It is all right, **if** somebody has decided it.

## Do not knock at a door for ever

If a model has failed five times in a row, we leave it alone for 30 seconds. All calls go directly to plan B, without waiting. This is the **circuit breaker** from Module 6. Without it, each customer first waits until the first model does not answer, and only then gets help.

## Plan B has a price

```text
feature    model      answers  plan B  USD per 1,000    ms
copilot    mini-1         191       0         0.0008    32
copilot    large-1         20      20         0.0712   431
```

Look at the last two columns: per answer, 90 times more expensive in this table, and much slower. (Part of it is that many answers of mini-1 came from the cache.) For an hour it does not matter. If nobody notices that plan B has been running for three weeks, it does. **So every use of plan B is counted, and somebody looks at it.**

Three more traps:

- **The other model is not equal.** Prompts are made to measure. Plan B needs its own exam (next lesson), with *your* prompts.
- **Same provider, same problem.** Plan B at the same provider in the same region often fails at the same time.
- **Never keep the answer of plan B in the cache.** Otherwise the emergency lasts longer than the problem.

## And if everything is away?

Then the program needs an honest sentence, and a way without AI. Kavya gets the search results from Module 5 without the finished text. The refund of Module 6 can be filled in by hand. Agree on it before, and test it once by pulling the plug.

## The budget is a protection, too

Somebody builds a loop by mistake that asks the model 40 times per second, all weekend. On Monday the bill comes. So each feature has a budget per day, and a rule for what happens at the end of it:

```json
"copilot":   {"budget_usd_per_day": 2.0, "over_budget": "stop"},
"agent":     {"budget_usd_per_day": 5.0, "over_budget": "mini-1"}
```

The copilot stops and says who to ask. The agent goes on with a cheaper model. We made the budgets tiny and let the traffic run:

```text
agent      large-1          9 answers     USD per 1,000: 0.0757
agent      mini-1          24 answers     USD per 1,000: 0.0032
           11 ServiceQuotaExceededException   (summaries, "stop")
```

After nine answers the agent changed to the small model by itself. Is "stop" cruel? For a chat it is annoying. For a mistake in a loop it is the difference between 2 dollars and 2,000. Which rule fits is a decision of the **owner**, not of the programmer.

## Two limits, two reasons

- **Requests per minute** protect against a flood. They reset by themselves.
- **Money per day** protects against a slow leak that no limit per minute would find.

You need both. And an alarm at half of the budget, so that nobody is surprised at the end.

## Try it

For each AI feature you know, complete the sentence: "If the model is away for an hour, then ..." If you cannot finish the sentence, you have found something to do.

## What goes wrong

- **Plan B was never tried.** The model name has a typing mistake, and you find out at 14:20 on a Tuesday.
- **Three attempts for each of three models.** The customer waits a minute for an error. Give the whole thing one time limit.
- **One budget for everybody.** Then the test program from February eats the budget of the copilot.

## Remember

- Each feature has a plan B, or a decision to have none.
- Count each use of plan B, and do not keep its answers.
- Limit per minute against the flood, budget per day against the leak.

## Check yourself

**1. Why does the gateway not even try the broken model for 30 seconds?**

<details>
<summary>Answer</summary>

So that customers do not wait for a failure first, and the model gets a chance to recover.

</details>

**2. Why should plan B take the same exam?**

<details>
<summary>Answer</summary>

It is another model with other weaknesses. The same prompt may give worse answers with it.

</details>

**3. The limit of 600 requests per minute was never reached, and still the bill is high. What helps?**

<details>
<summary>Answer</summary>

A budget per day. A small but steady stream never reaches a limit per minute.

</details>

Next: [Lesson 8.3, The exam](03-the-exam.md)
