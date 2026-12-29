# Project 3: Five hundred coupons

*Time: 22 to 26 hours. Cost: 0, or a few hours of a small server from your free credits for step 6. Do the four labs first.*

Priya calls on Tuesday. "For Republic Day we want a coupon. `REPUBLIC26`, 26 percent off, at most 1,000 rupees, for the first **500** customers. Each customer once. Marketing has already printed the posters."

It sounds like one field in the order. It is the best exam question of this module, because every single lesson is in it.

## What you hand in

A repository of your own, for example `meridian-platform`:

```text
meridian-platform/
  README.md                    how to start and test it, in ten lines
  app/                         our backend plus your coupons
  tests/test_coupons.py        written before the code
  docs/questions.md            what you asked Priya and Grace, and what they said
  docs/failure-table.md        from the template, for "order with a coupon"
  docs/api-change.md           for the people who write the shop app
  docs/numbers.md              load test before and after, with PostgreSQL
```

You may start with our code from `app/`. The coupons are yours alone.

## The steps

**1. Ask first.** Write your questions before you open the answers. There are at least six.

<details>
<summary>What Priya and Grace say</summary>

- *Is the 26 percent before or after other discounts?* There are no others.
- *Round how?* To the paisa, half up is fine. Grace wants to see it in a test.
- *The customer cancels. Does the coupon go back into the pot?* "Yes!" says Priya. "Only if it was not paid yet," says Grace. They discuss. Result: it goes back when the order is cancelled **before** shipping, and the customer may use it again.
- *A returned order?* No, then it is used up. The refund is only what the customer really paid.
- *Cash on delivery?* Allowed.
- *When does it end?* 26 January 2027, 23:59 **Indian time**.
- *What does customer 501 see?* "Sorry, all coupons are gone", and then they may order without it. The order must not simply go through at the full price.

</details>

**2. The failure table.** Fill in [the template](../templates/failure-table.md) for "order with a coupon". Where can it break between two steps?

**3. Tests first.** At least these must exist, and they must be red before you write the code:

- the server calculates the discount, and a discount sent by the client is refused
- at most 1,000 rupees off
- the same request twice, with the same key, uses **one** coupon
- the same customer cannot use it twice, also not with two requests at the same moment
- 60 customers fight for the last 5 coupons, on PostgreSQL: exactly 5 get it
- sold out of goods: the coupon is not used up
- cancelled before shipping: it is free again
- one minute before and one minute after the end, in Indian time

**4. Build it.** Some hints. How many are used is a number in a table, and you know from lesson 3.3 how to count it up. "Each customer once" is a rule that a database can guard for you (`UNIQUE`). What must be in the same transaction?

**5. Make it visible.** An event when the last coupon is gone, so that marketing can stop the advertising. A metric for used coupons. And a line in the KPI answer for Priya.

**6. In the cloud (optional).** Bring your version to the server from [lab 3.4](../labs/lab-3-4-a-queue-in-aws.md).

**7. Defend it.** Ten minutes for a friend who plays Grace. She asks: "How do you know that it was not 501?" Do not show slides. Show the test, let it run, and let her choose the number of customers.

## How it is judged

| | 0 points | 1 point | 2 points |
|---|---|---|---|
| **Never 501** | Look, then write | Right with SQLite | Proven with PostgreSQL and 60 at once |
| **Together or not at all** | Coupon and order in two commits | One transaction | The same, and a test for every way to fail |
| **Twice is once** | A second try uses a second coupon | The key works | Also two requests at the same moment |
| **The server decides** | The client sends the discount | The server calculates | Client values are refused with a clear code |
| **Questions** | None | Five good ones | One of them has changed the design, and you can say how |
| **Clear "no"** | 500 or one text for everything | Fixed codes | The app can decide for each code what to show |
| **Visible** | Nothing | Log and metric | Marketing hears when it is over |
| **Papers** | Missing | Filled in | Somebody could write the shop app from them without calling you |

12 of 16 points are good. With 14 you can show it in an interview.

There is no solution in this folder, on purpose. The tests of step 3 tell you if yours is right. Compare your code with `services/orders.py`: it should look as if the same person had written it.

## What is in this folder

| | |
|---|---|
| `app/main.py` | Puts everything together |
| `app/api/`, `app/services/`, `app/domain.py` | Doors, work, rules |
| `app/events.py`, `app/consumers.py`, `app/worker.py` | Outbox, listeners, the other side of the queue |
| `app/realtime.py` | WebSocket |
| `app/gateway.py`, `app/simulate.py` | The pretend payment partner, and a pretend day |
| `tools/loadtest.py`, `tools/watch.py` | Pressure, and live events in the terminal |
| `tests/` | 72 tests: `python -m pytest`. With `TEST_POSTGRES_URL=...` on PostgreSQL (this empties the database!) |
| `aws/backend.yaml` | Server, worker, queue, dead-letter queue, alarm |

## What this backend does not do yet

Honest lists make trust. Ours: no change of the tables without a new start (in a real project you would use a tool like *Alembic*), no token that can be called back before it ends, no traces, one database without a copy. Some of this comes in later modules. Which one would you do first, and why?

Next: [Module 4, The Ops Dashboard](../../04-ops-dashboard/README.md). The API can do everything now, and nobody in the warehouse can use it.
