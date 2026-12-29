# Lesson 7.4: The waiting line

*Reading: 11 minutes. You need: lesson 7.3.*

Reading is solved. Now somebody presses **Buy**, 35 times in one second. That cannot come from a cache.

In a good restaurant nobody expects the food in the same second. The waiter writes it down, says "It is coming", and pins the paper to the board. The kitchen takes one paper after the other. If 40 guests come at once, the board gets longer. The kitchen does not get faster, and it does not catch fire.

## Accept now, do it a little later

This is a **queue**. The shop puts the order into it and answers at once:

```text
202 Accepted     "I have it, and I will take care of it."
```

Not 201 *Created*. This is a small, honest difference. Behind it, **workers** take one order after the other: payment, stock, e-mail.

![A queue between shop and kitchen](../images/queue.png)

What have you won?

- The customer waits 100 milliseconds, not 3 seconds.
- A wave becomes a flat line. You build for the average and not for the worst minute.
- The backend may be **down for three seconds**, and no order is lost. In lab 7.4 you see it.

What does it cost? The customer does not know at once if it worked. You need a page "We are working on it", an e-mail, and an answer for "Sorry, the last one was sold a second before you." **A queue is a promise. Somebody must keep it.**

## How many workers?

The sale starts at minute 60. One worker does 2 orders per second:

```text
                                       most waiting  longest wait  empty again
7 workers                                    18,900        22 min   minute 154
12 workers                                    9,900         7 min    minute 91
7 workers, 25 when more than 500 wait         1,620         2 min    minute 74
18 workers, no queue needed                       0         0 min   never full
```

![The line with 7 workers and with a clever rule](../images/backlog.png)

Look at the first line. The sale is over long ago, and the queue is still full, for an hour. Work that you did not do does not disappear.

The third line is the clever one: few workers most of the time, and many when the line grows. This is **autoscaling**. As a signal, take the length of the line, better still the **age of the oldest order**. "3,000 are waiting" says nothing to Sofia. "The oldest is four minutes old" does.

## Things that happen twice

Most queues promise: **at least once**. If a worker dies after the payment and before it says "done", the order comes back, and the next worker gets it. That is good, since nothing is lost. And it is dangerous, because it is paid twice.

You know the medicine: a key. Our ticket is the key of the table, so the second time changes nothing. **At least once + idempotent = exactly once, as far as anybody can see.**

## The poisoned order

One order has a negative total. The worker crashes. The order returns. The next worker crashes. All day long one broken paper keeps your kitchen busy.

So after three attempts it goes into a **dead letter queue**, a box for special cases. An alarm rings, a person looks, repairs the cause, and puts it back. A dead letter queue without an alarm is a waste bin.

## When not to use one

- The customer needs the answer to go on, for example "Is the card valid?".
- Nobody has a plan for "it did not work".
- The line is always growing. Then you do not need a queue, you need more workers. A queue helps against **waves**, never against a flood.

You have built this before: the outbox of Module 3 is a queue inside the database, and the refunds of Module 6 waited in a table. Same idea, other clothes.

## Try it

```bash
python -m scale backlog
```

Then open `scale/backlog.py` and change the number of workers in `main`. How many workers do you need, so that nobody waits longer than five minutes?

## What goes wrong

- **201 instead of 202.** You promise something that has not happened.
- **Nobody watches the age.** Everything is green, and orders are two hours old.
- **Order matters, and you forgot it.** "Cancel" overtakes "buy" because two workers were at work.

## Remember

- A queue changes a wave into a flat line. It does not help against a flood.
- At least once, so every step needs a key.
- Broken messages go to a box with an alarm.

## Check yourself

**1. What does 202 say to the customer, and what does it not say?**

<details>
<summary>Answer</summary>

"I have your order and take care of it." It does not say that it is paid or that the item is still there.

</details>

**2. Why is the age of the oldest order a better signal than the number of waiting ones?**

<details>
<summary>Answer</summary>

It says directly how long a customer waits, however fast the workers are.

</details>

**3. What happens to an order that crashes every worker?**

<details>
<summary>Answer</summary>

After a few attempts it goes into the dead letter queue, an alarm rings, and a person looks at it.

</details>

Next: [Lesson 7.5, Say no, and say it early](05-say-no-early.md)
