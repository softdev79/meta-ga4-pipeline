# Lesson 3.6: Tell everybody, but only the truth

*Reading: 13 minutes. You need: lesson 3.5.*

An order was placed. Who wants to know?

- Arjun's dashboard, now
- the stock watcher: is the shelf nearly empty? Then order new pans
- tomorrow perhaps the marketing team, the accounting, a partner

If the function "place order" calls them all one after the other, it knows everybody and waits for everybody. If accounting is slow, the customer waits. So we turn it around: the function only says **"this happened"**. Such a sentence is called an **event**. Who listens is not its business.

## Two steps, one gap

The first idea:

```python
save(order)
send(event)
```

You have practised this in Module 2 and see the gap: a crash in between, and the order exists, but nobody knows it. No restock, no line on the dashboard.

The other way round? First send, then save. If saving fails, everybody has heard of an order that does not exist.

You cannot put both into one transaction. The database and the outside world do not share one.

## Put the letter into your own outbox

So we write the event into **our own database**, in the same transaction as the order:

```python
session.add(order)
emit(session, "order.placed", person.username, order.id, ...)      # a row in the table "events"
```

Now both are saved, or none. In the background a small loop, the **relay**, looks for events that have not been sent, sends them, and ticks them off:

![The outbox: write first, send later](../images/outbox.png)

This is the **transactional outbox**. It is one of the most useful patterns that you will learn here.

And if the relay crashes after sending and before ticking off? Then it sends the event again. So the same rule as for payments: **at least once**. Every listener writes down the number of each event it has done, in the same transaction as its work. The second time it does nothing.

We tried it. The relay was asleep, an order came in, and we killed the server with `kill -9`:

```text
outbox_events_waiting 1.0        before the crash: saved, not sent
outbox_events_waiting 0.0        one second after the restart
```

Nobody did anything by hand.

## A queue between two programs

On one small server the relay can call the listeners itself. When there is more work, you put a **queue** in between. In AWS it is called **SQS**:

![A queue and a drawer for difficult letters](../images/queue.png)

The API puts messages in. A second program, the **worker**, takes them out. What do you win?

- The worker may be slow or broken. The orders still come in.
- On Black Friday you start ten workers and not one.
- You can restart one without the other.

Three things you must know about SQS:

**It does not delete by itself.** A message that a worker takes becomes invisible for 60 seconds. If the worker deletes it, it is gone. If the worker dies, the message appears again. So: **delete only after the work is saved.**

**A message can be poison.** One letter makes the worker crash every time. It comes back, and back, and back. After five tries SQS puts it into another drawer, the **dead-letter queue**, and an alarm calls a person. The others go on.

**A group can fail in part.** You send ten messages, SQS answers "OK", and in the answer is a list: `Failed: 2`. No exception. If you do not look into it, two events are lost. Our code looks, and there is a test for it.

## What the stock watcher does

`consumers.py` has one listener today. When a product falls to its limit, it opens **one** request for new goods. If there is one already, it does nothing. And it writes a new event, `stock.low`, which goes through the same outbox.

## Try it

```bash
python -m pytest tests/test_events.py -v
```

Look for `test_a_crash_after_sending_means_sent_twice_never_lost`. How does the test make the crash?

## What goes wrong

- **An event with too little in it.** "Order 5 changed." Now ten listeners come and ask what has changed. Put in what they need, but no private data.
- **An event that gives orders.** `send_restock_email` is a command to somebody. `stock.low` is a fact. Facts stay true, even when next year nobody sends e-mails any more.
- **A queue without a look at the age.** How old is the oldest message? This number tells you more than how many there are.

## Remember

- Save the event together with the change. Send it later.
- At least once, so every listener must be safe to call twice.
- Delete a message after the work, and give poison its own drawer.

## Check yourself

**1. Why not simply send the event right after the commit?**

<details>
<summary>Answer</summary>

Because of the gap. A crash after the commit and before the sending, and the event is lost without a trace. In the outbox it waits until it was sent.

</details>

**2. A worker deletes the message first and then does the work. What can happen?**

<details>
<summary>Answer</summary>

It crashes during the work, and the message is gone for ever. Work first, delete afterwards.

</details>

**3. In the dead-letter queue there are 400 messages from this morning. What do you do first?**

<details>
<summary>Answer</summary>

Read one of them and find the reason. Only when the cause is repaired do you send them back into the main queue. Otherwise they all come back after five tries.

</details>

Next: [Lesson 3.7, Live, without pressing F5](07-live.md)
