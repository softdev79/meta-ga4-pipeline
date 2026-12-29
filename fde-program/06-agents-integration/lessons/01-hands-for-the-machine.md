# Lesson 6.1: Hands for the machine

*Reading: 11 minutes. You need: Module 5.*

The copilot has been running for four weeks. Kavya from Sofia's team likes it, and she has a wish:

> "It tells me that a late parcel gives 10 percent back. Very nice. But is **this** parcel late? For that I open the order, then the page of the courier, then the CRM, then a calculator, and then I write to Sofia to approve it. Can't it do that?"

Five windows, eleven minutes, for a refund of 400 rupees. The copilot knows the rule. It has no hands.

## What is an agent?

A big word for a small thing. An **agent** is a language model in a loop, with tools:

1. The model gets the question and a list of tools.
2. It answers with words, or it says: "Please call `track_parcel` with 126."
3. **Our program** calls the tool and gives the result back.
4. Again from step 1, until the model has only words left.

![The loop](../images/loop.png)

The most important word is *our*. The model runs nothing. It can only write a wish on a piece of paper. What happens with the paper is your code, and there you can say no.

This is all of it, shortened from [loop.py](../project/agent/loop.py):

```python
for step in range(1, max_steps + 1):
    thought = brain.think(messages, tools())       # words, or wishes
    messages.append(thought.message())
    if not thought.calls:
        return thought.text                        # only words: finished
    results = [desk.call(c.name, c.args) for c in thought.calls]
    messages.append({"role": "tool", "results": results})
return "I could not finish this in time. Please ask a colleague."
```

Read it twice. Every framework that sells you agents has this loop inside.

## Watch it work

```bash
python -m agent loop --sandbox "Order 126 came late. Can the customer get money back?"
```

```text
  step 1: get_order(order_id=126) -> Order 126 is delivered, ₹4,099
  step 2: track_parcel(order_id=126) -> Delivered on 27 Dec, 3 days late
  step 3: check_refund(order_id=126, reason=late_delivery) -> Allowed: ₹409.90
Yes, the customer can get ₹409.90 back. 10% of the order value, at most ₹500. (Refunds policy 3.1). Shall I ask for approval?
```

Nobody has written "first the order, then the courier". The next step comes from what the last one has brought. For an order that was not shipped yet, it leaves the courier out.

## Do you need one at all?

Often not. Look at the way to the answer:

| The way | Take |
|---|---|
| Always the same steps | A normal program. Cheaper, faster, always the same |
| The same steps, one of them needs language | A program that calls a model once ("Which reason fits to this e-mail?") |
| The way depends on what you find | An agent |

"Every night, sum up all refunds" is no agent. "Find out what is wrong with this order" is one. If you can draw the way on paper, build the paper.

## The four new dangers

When a machine only talks, it can be wrong. When it acts, it can **do** something wrong:

- It calls the wrong tool, or invents a number. → lesson 6.2
- It does something that this person is not allowed to do. → lesson 6.3
- The other system does not answer. → lesson 6.4
- Somebody else gives it orders. → lesson 6.7

And it can run in a circle and burn money. So `max_steps = 8` is not a detail. An agent that needs more than eight steps for a refund is lost.

## Try it

Think of a task that you did this week and that needed three windows. Write down the tools, not more than five. Which of them only read, and which change something?

## What goes wrong

- **An agent for everything.** Then you wait three seconds and pay for something that an `if` can do.
- **40 tools.** The model gets confused, as you would. Start with five.
- **No limit.** Steps, time and money each need one.

## Remember

- An agent is a model, tools and a loop. Our code runs the tools.
- Is the way always the same? Then no agent.
- Limit the steps from the first day.

## Check yourself

**1. The model "calls" `get_order`. What really happens?**

<details>
<summary>Answer</summary>

It writes a name and arguments as text. Our program reads them, checks them, runs the function and sends the result back.

</details>

**2. Every Monday a report is made from three systems, always the same. Agent or program?**

<details>
<summary>Answer</summary>

A program. The way never depends on what is found.

</details>

**3. What happens after eight steps without a result?**

<details>
<summary>Answer</summary>

The loop stops and says honestly that it did not finish. A person takes over.

</details>

Next: [Lesson 6.2, A tool is a small contract](02-a-tool-is-a-contract.md)
