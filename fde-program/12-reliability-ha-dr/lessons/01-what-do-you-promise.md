# Lesson 12.1: What do you promise?

*Reading: 10 minutes. You need: lessons 7.2 and 11.9.*

"It must never go down," says Priya. Daniel nods. Everybody in the room nods.

You could nod too. Then you have just promised something that nobody on earth can deliver: not Amazon, not your bank, not a hospital. Ask instead: **"What happens if it is away for five minutes? For an hour? For a day?"** Now a real talk begins.

## Three numbers

| Name | Question | Example for Meridian's orders |
|---|---|---|
| **SLO**, the goal | How often must it work? | 99.9% of all requests in 30 days |
| **RTO**, time to come back | How long may it be away after a catastrophe? | 30 minutes |
| **RPO**, data that may be lost | How many minutes of work may disappear? | 0 for a dead server, 5 minutes for a dead region |

RTO looks forward from the accident, RPO looks backward. RTO is about patience, RPO about lost orders.

![Two questions, one accident](../images/rto-rpo.png)

Each part of the system gets its own numbers. If the copilot is away for an hour, Sofia's team reads the manual itself. If the orders are away for an hour, trucks stand still.

## A chain is weaker than each of its links

Let us count (`python -m sums chain`):

```text
Our parts: front door 99.99%, one server 99.0%, one database 99.9%, payment partner 99.5%

our shop                                                     works  away per year
one server, one database, we wait for the payment partner  98.397%       5.9 days
two servers                                                99.381%       54 hours
two servers, database with a second copy                   99.480%       46 hours
... and we do not wait for the partner (queue, later)      99.980%    106 minutes
```

Parts in a row are multiplied, and it always gets worse. Copies next to each other make it better. But look at the last line. The biggest step did not come from more machines. It came from a design decision of Module 3: **do not wait for the partner while a customer waits for you.**

(These percentages are examples for calculating. Ask for the real ones.)

## The budget of errors

99.9% sounds like "nearly never". Turn it around: 0.1% *may* go wrong. In 30 days that is 103,680 of our 103 million requests. Or 43 minutes in which nothing works.

This is a **budget**, and you may spend it:

- Budget left? Bring out new things. Take a risk. Hold a game day.
- Budget empty? Stop new things, and repair first.

So the old quarrel between "we want new features" and "we want peace" gets a number that both sides agreed on *before* the quarrel.

And if there is budget left every month? Then you are too careful, or you pay too much.

## The price of a nine

| Promise | Away per month | What it needs |
|---|---|---|
| 99% | 7 hours | One server, good backups, somebody who looks after it |
| 99.9% | 44 minutes | Two of everything, automatic takeover, alarms at night |
| 99.99% | 4 minutes | No person can react in 4 minutes. All repairs must be automatic |

Each further nine costs several times more than the one before. So the honest answer to "never" is a small table with prices. Daniel can read such a table.

## Try it

Write RTO and RPO for four things at Meridian: orders, stock numbers, copilot, the dashboard for managers. Then ask yourself for each one: who would notice first, and what would this person do on paper?

## What goes wrong

- **Promising 99.9% on top of a part that promises 99.5%.** Read the promises of all the parts that you must wait for.
- **Measuring the server and not the customer.** "All servers were green" does not help when nobody could pay.
- **One number for everything.** Then either the copilot is too expensive or the orders are too weak.

## Remember

- Ask what an hour of standstill costs before you promise anything.
- RTO: how long away. RPO: how much is lost.
- The error budget is there to be spent.

## Check yourself

**1. The backup runs each night at 2:00. At 17:00 the disk dies. What is your RPO in practice?**

<details>
<summary>Answer</summary>

15 hours of work are gone. In the worst case it is 24 hours: that is what a nightly backup promises.

</details>

**2. Two parts in a row work 99.5% and 99.5% of the time. And both together?**

<details>
<summary>Answer</summary>

About 99%. You multiply: 0.995 × 0.995 = 0.990.

</details>

**3. Why did "do not wait for the partner" bring more than a second database?**

<details>
<summary>Answer</summary>

The partner was the weakest part that we had to wait for. The weakest link decides about the chain. Now a dead partner costs time later, but no order.

</details>

Next: [Lesson 12.2, Two of everything?](02-two-of-everything.md)
