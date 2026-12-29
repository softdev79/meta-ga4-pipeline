# Lesson 6.6: When the power goes out

*Reading: 11 minutes. You need: lesson 6.5, lesson 3.4 about safe repeating.*

Friday, 17:40. The agent asks for a refund. Priya is in a meeting. At 18:00 you publish a new version, and all programs restart. On Saturday the machine is replaced. On Monday at 9:12 Priya presses *Approve*.

And now? The program that had been waiting has been dead for two days.

## Waiting without staying awake

A program that waits for hours in `while True: sleep()` is a bad idea. You need a program that can **die and come back**, and still knows where it was. This is called **durable execution**.

The trick is old. You know it from a hospital: every nurse writes into the file what was done. When the shift changes, the next one reads the last line and goes on.

We use **LangGraph** for this. You describe the work as a graph, small steps with arrows:

```text
START -> wait_for_person -+-> check_again -+-> pay -> tell_crm -> END
                          |                +-> END      (the order changed while we waited)
                          +-> tell_crm -> END           (the person said no)
```

After every step the state is saved in a database. That is a **checkpoint**. If the program dies, another one reads the last checkpoint and goes on with the next step.

## The pause button

```python
def _wait_for_person(self, case):
    answer = interrupt({"question": f"Refund {money(case['amount_paise'])} on order ..."})   # stops here
    return {"answer": answer}                                                              # goes on here
```

`interrupt` saves everything and ends the program. Really ends it. Two days later:

```python
self.graph.invoke(Command(resume={"decision": "approve", "by": "priya"}), thread)
```

There is one trap that everybody steps into. When it goes on, the step begins **from its first line**, not from the line with `interrupt`. If you had sent an e-mail before it, it would be sent twice. So this step does nothing but wait.

## Look again before you pay

Between Friday and Monday the world went on. Perhaps somebody refunded the order by hand on Saturday. So after the pause we do not trust the old facts:

```python
left = order["paid_paise"] - already_refunded
if left >= case["amount_paise"]:
    return {}                       # fine, go on
return {"stopped": f"Only {money(left)} can still be refunded on this order."}
```

A general rule: **after each long wait, check again.**

## The worst moment

The worst moment to die is *in the middle of paying*. The request is on its way. Has the backend got it? The program comes back and cannot know. So it pays again, with the same key:

```python
self.backend.refund(..., key=f"approval-{case['id']}")
```

The backend sees the key and says: "I have that already, here is the refund." This is idempotency from Module 3, and now you see why it was worth the work. **Durable execution means: every step may run twice. So each step must be safe to run twice.**

## We tried it

We stopped the backend and then pressed *Approve*:

```text
08:51:58  sofia   asked     ₹500, Refunds policy 3.1, needs manager
08:52:02  priya   approved  ₹500
08:52:03  agent   problem   The Meridian backend does not answer (ConnectError). Will try again.
08:52:04  agent   problem   The Meridian backend does not answer (ConnectError). Will try again.
08:52:09  priya   paid      ₹500, refund 2
```

Priya did not have to press again. A clock calls `resume` every 15 minutes and looks for requests that are approved and not paid. You do the same in lab 6.3.

## Do you need a framework?

For the loop of lesson 6.1: no, it has 20 lines. For pausing, checkpoints and going on after a crash: you can write it with a table of your own, and many teams do. A framework saves you two weeks and costs you a dependency that changes quickly. That is why only two files in our project know LangGraph, [chat.py](../project/agent/chat.py) and [refunds.py](../project/agent/refunds.py). Rules, tools and partners do not know that it exists.

For very long and important workflows there are services such as AWS Step Functions. The idea stays the same.

## Try it

Take any workflow at your work or in your life with a waiting time, such as a passport or a loan. Which step must not happen twice? What has to be checked again after the waiting?

## What goes wrong

- **Side effects before the pause.** E-mail, log, payment: all of it runs again.
- **The state is in memory.** Works on your laptop, until the first deploy.
- **"It will not crash just then."** With 50 requests a day it will, within the first month.

## Remember

- Save after each step, then a crash is only a pause.
- After waiting, check again.
- Every step can run twice. Build it for that.

## Check yourself

**1. The program dies between "pay" and "tell the CRM". What happens on resuming?**

<details>
<summary>Answer</summary>

The payment is saved as done, so it goes on with the CRM. If it died before saving, it pays again with the same key, and the backend pays only once.

</details>

**2. Why should nothing stand before `interrupt` in the same step?**

<details>
<summary>Answer</summary>

On resuming, the step starts from its beginning. Everything before the pause would happen a second time.

</details>

**3. Why does only a small part of our code know LangGraph?**

<details>
<summary>Answer</summary>

So we can exchange it. The rules and the tools are the valuable part, and they are plain Python with simple tests.

</details>

Next: [Lesson 6.7, Notes from strangers](07-notes-from-strangers.md)
