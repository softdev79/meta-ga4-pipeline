# Lesson 8.9: Watching the fleet

*Reading: 10 minutes. You need: lessons 8.1 to 8.4.*

A normal program is either up or down. AI has a third state: **it is up, and it is wrong.** All lamps are green, the answer comes in 200 milliseconds, and it says that gift cards can be paid out in cash.

So the usual monitoring is needed, but not enough.

## Four questions every morning

| Question | Number |
|---|---|
| Does it work? | errors, time to the first word, slowest one percent |
| What does it cost? | dollars per feature, per answer, per day |
| Is it good? | thumbs down, exam, sample checked by a person |
| Is it used? | people per week, share of the cases in which it helped |

The last line is forgotten most often. An AI feature that nobody uses is cheap, fast, and never wrong.

```bash
python -m gateway report
```

```text
day         feature    model      answers  cache  plan B  tokens in     out      USD  USD per 1,000    ms
2026-12-29  agent      large-1         66     0%       0      3,450     682   0.0049         0.0749   448
2026-12-29  copilot    large-1         20     0%      20      1,065     179   0.0014         0.0712   431
2026-12-29  copilot    mini-1         191    75%       0      2,599     440   0.0002         0.0008    32
2026-12-29  summaries  mini-1          18    28%       0        693     131   0.0000         0.0024    91
```

"Who was that?" Daniel has asked. Now the answer takes five seconds. The agent uses one fifth of the answers and three quarters of the money. Is that all right? Ask the owner. Perhaps a smaller model would pass the exam of the agent, too.

## Nobody has changed anything

The nastiest case. Monday, thumbs down go up. No release, no new prompt, no new document. What has changed?

**The model.** A provider can improve something behind the same name. "Improve" for everybody is sometimes "worse" for you.

So the models that are in use take the exam again **each night**:

```bash
python -m gateway watch
```

```text
ok     large-1    exam before: 98%, tonight: 98%
ALARM  mini-1     exam before: 95%, tonight: 80%
```

(You can play this: `PRETEND_DRIFT=mini-1 python -m gateway watch`.) 40 questions cost less than a cent. For this you know at seven in the morning what your customers would have told you at eleven.

Protection number two: take model names with a fixed version, if the provider has them, not "latest".

## What stands in the log, and what does not

One line for each call:

```json
{"kind": "model_call", "feature": "copilot", "gen_ai.response.model": "mini-2",
 "gen_ai.usage.input_tokens": 35, "gen_ai.usage.output_tokens": 8, "ms": 186,
 "trace_id": "5cb582657dd143df", "cached": false, "candidate": true, "usd": 0.0000023, "tried": []}
```

Feature, model, tokens, time, money, was it a bird, was it plan B. The names with `gen_ai` come from a standard called OpenTelemetry, so other tools understand them.

What is **missing**? The question and the answer. On purpose. People write everything into a chat: names, illnesses, card numbers. If it stands in the log of the gateway, then 20 people can read it, for years.

But you need examples in order to get better! Right. So the *feature* keeps some, not the gateway: cleaned of personal data (Module 5), for 30 days, for few people. And the `trace_id` connects both. If Kavya complains, she gives you the number, and you find the call.

## Alarms

Few, and each one must be worth getting up for:

1. **Nobody answers.** Model and plan B failed together, more than five times in five minutes. *Now.*
2. **It got worse.** The nightly exam fell. *In the morning.*
3. **Too expensive.** Half of the budget is gone before noon. *In the morning.*

Everything else is a chart that you look at with your coffee. More about this in Module 12.

## The list of all AI

At the end you make a list, and it is worth more than the dashboard. For each feature: what does it do, who is the owner, which model, which data goes there, what happens if it is wrong, who has tested it and when. One page.

Meera from InfoSec will ask for it (Module 13). Auditors ask for it, more and more laws ask for it. And if a provider switches off a model in 60 days, you look at the list and know after a minute what there is to do. There is a [template](../templates/ai-register.md).

## Try it

What does one of your AI features cost per **solved case**, not per call? If the copilot helps in 60 of 100 cases, and a case costs four calls, divide accordingly. This number is the one that Grace understands.

## What goes wrong

- **Only technology is watched.** Everything green, everything wrong.
- **Prompts in the log**, "for debugging". Two years later it is a data protection case.
- **40 charts, no owner.** Then nobody looks at any of them.

## Remember

- AI can be up and wrong. Watch the quality as well.
- Repeat the exam each night. The model may change without you.
- In the log: numbers and a trace id. No questions, no answers.

## Check yourself

**1. Nobody released anything, and the answers got worse. How do you find out why?**

<details>
<summary>Answer</summary>

Look at the nightly exam. If it fell, the provider changed the model. Otherwise look at the documents and at what people ask.

</details>

**2. Why are the questions of the customers not in the gateway's log?**

<details>
<summary>Answer</summary>

They can hold personal data, and many people can read logs. The trace id is enough to find a case.

</details>

**3. Which number shows whether an AI feature is worth its money?**

<details>
<summary>Answer</summary>

The cost per solved case, together with how many people really use it.

</details>

You have finished the lessons. Go on with the [labs](../labs/) and then the [project](../project/README.md).
