# Lesson 8.1: One door

*Reading: 10 minutes. You need: Modules 5 and 6.*

Daniel puts a bill on the table. "AI, 1,840 dollars. Who was that?"

The copilot has a key for a model. The agent has one. Arjun's team has built a little program that sums up damage reports, with a key that somebody found in an old e-mail. There is a test from February that still runs every night. Nobody knows which one of them cost 1,840 dollars.

And it gets worse. The provider has written: the old model will be switched off in 60 days. Where is it used? Silence.

## The telephone exchange

A hundred years ago you did not dial a number. You lifted the receiver, a person at the exchange answered, and they connected you. They knew all lines. If one was broken, they took another one. In the evening they knew who had called whom, and for how long.

An **AI gateway** is this exchange. All programs talk to it, and only it talks to the models.

![One door for all](../images/door.png)

What it does for every call, in this order:

1. **Who are you?** Each feature has its own key.
2. **May you?** Limit per minute, budget per day.
3. **Did somebody just ask the same?** The cache.
4. **Which model?** The settings decide, not the program.
5. **It does not answer?** Plan B.
6. **Write it down.** Tokens, money, time.

You have built all of these before, for one program at a time. The new thing is the place: **once, for all.**

## The program does not know the model

This is the most important line of the module. The copilot does not ask for "mini-1". It asks for "copilot":

```bash
curl -X POST http://127.0.0.1:8400/model/copilot/converse -d '{"messages": [...]}'
```

```text
x-gateway-model: mini-1
x-gateway-cached: false
x-gateway-trace: 5cb582657dd143df
```

Which model that is stands in a file:

```json
"copilot": {"owner": "Sofia Khan", "active": "mini-1", "fallback": ["large-1"],
            "budget_usd_per_day": 2.0, "requests_per_minute": 600}
```

The provider switches off the old one? You change one word in one place. No program is built again, nobody works on a Sunday.

Look at the first entry: an **owner**. A name, not a team. If the budget is empty, the error message says: "Ask Sofia Khan."

## Speak a language that everybody knows

Our gateway could have its own protocol. Then every program would need new code. Instead it speaks exactly like Amazon Bedrock. For the copilot from Module 5 the change is one environment variable:

```bash
export AWS_ENDPOINT_URL_BEDROCK_RUNTIME=http://127.0.0.1:8400
```

Not one line of Python. In lab 8.2 you will see it work. If you want people to go through your door, make it look like the door they already use.

## One key for each feature

The key of the agent does not open the budget of the copilot. If a key gets lost, you lock out **one** feature for ten minutes, not the whole company. And the real key to the provider is only in one place, in the gateway. Nobody can find it in an e-mail any more.

## The price

You have just built a place through which everything must go. If it fails, all AI fails. So:

- It must be **boring**. No clever ideas, few dependencies.
- It must be **able to run several times** at once (Module 7).
- It should be **fast**: some milliseconds, compared to a second for the model.
- **Its owner is a team** and not the person who had time last spring.

Do you need one with one AI feature? No. With three, yes. The moment is when somebody asks "Who was that?" and nobody knows.

There are finished ones, too, free and paid. We build a small one because you should know what is inside. For a customer, look at the finished ones first.

## Try it

Count the AI in your daily life at work or college: chat tools, helpers in the editor, in the mail. Who pays, who knows what is sent there? That silence is the reason for this module.

## What goes wrong

- **The gateway becomes a product with 100 functions.** Every program waits for it.
- **It is only a rule on paper.** If the providers can still be reached directly, somebody will do it. The key must be only in one place, and the network closed (Module 10).
- **Owner: "the platform".** That is nobody.

## Remember

- One door: keys, limits, cache, choice, plan B, bookkeeping.
- A program asks for its feature, not for a model.
- Speak a language that the programs know already.

## Check yourself

**1. Why does the copilot not ask for a certain model?**

<details>
<summary>Answer</summary>

So that the model can be changed in one place, in a second, without building the copilot again.

</details>

**2. What do you win by giving each feature its own key?**

<details>
<summary>Answer</summary>

You know who used how much, each has its own budget, and a lost key only affects one feature.

</details>

**3. What is the greatest danger of a gateway?**

<details>
<summary>Answer</summary>

Everything depends on it. It must be simple, run several times, and have a real owner.

</details>

Next: [Lesson 8.2, When the model is away](02-when-the-model-is-away.md)
