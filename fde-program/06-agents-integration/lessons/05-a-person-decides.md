# Lesson 6.5: A person decides

*Reading: 11 minutes. You need: lesson 6.4.*

Grace has one sentence for you: "A person signs, always. No machine pays out money here."

You could answer that the machine makes fewer mistakes. Perhaps it is even true. But this is not about mistakes. It is about **responsibility**. A machine cannot take it. If something is wrong, somebody must be able to say: "I decided that, for this reason."

## Prepare, then ask

So the agent does the work and stops before the last step:

![The way of one refund](../images/refund.png)

This is called **human in the loop**. The hard part is not the button. The hard part is that people press "Approve" without looking when it is the fortieth one today.

## Make thinking easy

This is what Sofia sees:

![An approval with its reasons](../images/screen-approvals.jpg)

- **What** will happen: ₹500 on order 105667.
- **Why**: late delivery, 10 percent, at most 500.
- **Facts**, from the systems and not from the model: promised for 23, delivered on 28 December.
- **The rule**, with its number, so she can look it up.
- Two buttons of different weight. No third one with "Approve all".

She needs five seconds, and she has really decided. If she must open three windows first, she will stop doing it after a week, and then your safety is only theatre.

Never let the model write the reasons. It would write convincing ones, also when it is wrong.

## Who may decide what?

| Amount | Who |
|---|---|
| up to ₹2,000 | support |
| up to ₹25,000 | a manager |
| above | a manager and Finance, on paper |
| customer with more than 3 refunds in 90 days | always a manager |

It is checked **when the button is pressed**, on the server, not only when the page is drawn:

```text
$ python -m agent decide 9b4292973e1a approve --as sofia
Not possible: This amount needs the role manager.
```

The amount was only ₹500. But the customer had 4 refunds. The page tells the manager, with a note: *Do not tell the customer.* And the agent, which talks to the support team, does not get this sentence at all. What it does not know, it cannot repeat.

## Two at once

Kavya asks for the refund. Ten minutes later her colleague does the same. Now two requests are waiting, two managers approve them, and the customer gets it twice.

So each order can have **one** open request, and the database makes sure of that, not an `if`:

```sql
CREATE UNIQUE INDEX one_open_request ON approvals(order_id)
WHERE status IN ('waiting', 'approved');
```

The second one hears: "Somebody already asked for this refund." And when Sofia and Priya press at the same moment, one of them wins: "Somebody was faster: this request is already paid." You know that sentence from Module 4.

## Requests get old

A request that waits for 48 hours is thrown away. Why? Because on Monday nobody remembers what it was about, and the facts have changed. Asking again costs nothing.

## Which actions need a person?

Not all. If everything needs a click, nobody looks any more. Three questions:

1. **Can you take it back?** A note in the CRM: yes. Money on a card: hardly.
2. **How big is it at worst?** One order or all of them?
3. **Who sees it?** A colleague or a customer?

Start with a person for everything that changes something. After three months you have numbers: 400 requests, 398 approved without change. Then go to Grace with this list, and let **her** suggest what may run alone.

## Try it

Think of the last time you clicked "I agree" without reading. What would the page need so that you had really decided?

## What goes wrong

- **The approval shows only the sentence of the model.** "The customer deserves a refund." Based on what?
- **The person who asks also approves.** For small amounts Meridian allows it. For large ones it needs a second pair of eyes.
- **Nobody measures.** If 100 percent are approved in two seconds each, you have no control, only a slower machine.

## Remember

- The machine prepares, a person is responsible.
- Show facts, rule and amount. Never let the model give the reasons.
- One open request per order, guaranteed by the database.

## Check yourself

**1. Why does the machine not pay small amounts alone, although it makes hardly any mistakes?**

<details>
<summary>Answer</summary>

Somebody has to be responsible. And a mistake in the rules would be repeated a thousand times before anybody sees it. Later, with numbers, the owner of the money can decide differently.

</details>

**2. Who writes the facts on the approval page?**

<details>
<summary>Answer</summary>

Our code, from the order, the courier and the CRM. Not the model.

</details>

**3. All requests are approved within two seconds. What does this tell you?**

<details>
<summary>Answer</summary>

Nobody reads them. Either the rule may run alone, or the page must be better. Both need a talk.

</details>

Next: [Lesson 6.6, When the power goes out](06-when-the-power-goes-out.md)
