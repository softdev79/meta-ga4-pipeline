# Lesson 12.5: Less, but not dark

*Reading: 11 minutes. You need: lessons 7.5 and 12.1.*

A power cut in a hospital. The lights in the corridor go out, the coffee machine is dead, and the lifts stand still. In the operating theatre, nobody even looks up.

Somebody has decided long before what gets the emergency power. Not the electrician, in the dark, in panic. This is the idea of this lesson. In English it is called **graceful degradation**.

## Twice as many as we can serve

The server can do 200 requests per second. 400 arrive. Half of them cannot be served, there is no trick. But look at what different rules make of it (`python -m sums overload`):

```text
Good answers:                                   pay  place an order  look at an order  look at products  dashboard
we let everybody wait                            4%              4%                3%                3%         3%
a short queue, the others get "later" at once   49%             49%               50%               50%        50%
the unimportant ones get "later" first         100%            100%               90%               10%         0%
```

![Who gets the emergency power?](../images/overload.png)

The first line is the surprise. The server is working at full power, and *nearly nobody* gets an answer. Why? The queue has grown so long that each visitor has given up before it is their turn. The server works hard for people who left long ago.

So: **a short queue and an early, polite no** are kinder than a long wait. And whoever decides what is important saves the shop.

## The list

The important work is not technical. It is one hour with Priya, on a quiet day:

| Step | What we switch off | What the customer sees | Who may decide it |
|---|---|---|---|
| 1 | Dashboard for managers updates once a minute | nearly nothing | works by itself |
| 2 | Copilot answers only from stored answers | "Please call us for special questions" | works by itself |
| 3 | Pictures small, no recommendations | a plainer shop | duty engineer |
| 4 | Only cash on delivery | a note at the checkout | Priya |
| 5 | A waiting room before the shop | "You are number 312" | Priya |

Notice step 4. If PaySwift is down, 58% of our customers do not notice, because they pay at the door. It is a business decision, and nobody in the engine room would have dared to take it alone.

## Four small tools

You have built them all already. Here is what they are for:

- **A time limit** on every call to somebody else. Without it, one slow partner holds all your workers, and *you* are down. Module 3.
- **Try again, but politely:** a few times, with growing pauses and a bit of chance. A thousand clients that all try again after exactly one second are an attack. Module 2.
- **The fuse** (circuit breaker): after five errors in a row, stop asking for half a minute. The partner can recover, and your customer gets a quick answer. Module 8.
- **Do it later:** put it in a queue, say "accepted". Module 7.

## Walls in the ship

A big ship has walls inside. A hole floods one room, not the ship. Our program does the same thing (`python -m sums cells`): 8,000 customers, 8 servers, and *one* customer whose request kills every server that it reaches.

| How we share the servers | Customers who have nothing left |
|---|---|
| Everybody uses all 8 | 100% |
| 4 groups with 2 servers each | 25% |
| Each customer gets their own hand of two | 3.8% |

You need this only when you are big. But the question is always right: **how much breaks when this one thing breaks?** People call it the *blast radius*.

## Try it

You are the duty engineer of a food delivery service on New Year's Eve. Write the list with five steps. Which thing do you *never* switch off?

## What goes wrong

- **The emergency plan that depends on the broken thing.** The switch for "copilot off" is in the dashboard, and the dashboard is down. It is said that at Facebook in October 2021 even the doors of the offices did not open, because the badge readers needed the broken network.
- **Everything is important.** Then nothing is. Force an order: "If you could keep only one?"
- **Hidden trouble.** The shop works with less, nobody notices, and three weeks later there is still no copilot. A step that is switched on needs an alarm too.

## Remember

- Nobody profits from a long queue. Say "later" early.
- Decide on a quiet day, with the client, what goes first.
- Ask of each thing: how much breaks with it?

## Check yourself

**1. The server works at 100%, and still nearly nobody gets an answer. How can that be?**

<details>
<summary>Answer</summary>

It answers visitors who have already given up. The queue is longer than their patience.

</details>

**2. Why should a retry have a random pause?**

<details>
<summary>Answer</summary>

Otherwise all clients come back at the same moment and knock the service over again as soon as it gets up.

</details>

**3. Who decides that the shop takes only cash on delivery today?**

<details>
<summary>Answer</summary>

The business, here Priya. But the decision must have been prepared: the switch exists, was tried, and everybody knows whom to call.

</details>

Next: [Lesson 12.6, When a whole region is gone](06-when-a-whole-region-is-gone.md)
