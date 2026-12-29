# Lesson 7.7: What may be wrong for a moment?

*Reading: 10 minutes. You need: lessons 7.3 to 7.6.*

Two warehouses, one last pressure cooker. The line between them is broken for a minute. In Pune somebody orders. In Bengaluru somebody orders. What do you do?

- **Refuse both** until the line is back. Nothing wrong is sold. Two customers go to the competition.
- **Accept both.** Both are happy, for an hour. Then you must disappoint one.

There is no third way. This is the famous **CAP theorem**: when the line between two parts is broken, you can choose to be *consistent* or to be *available*. Not both. Clever people have looked for the hole in it for 25 years.

## It is not a technical question

Here most engineers make the mistake of deciding it alone. But "sell one too many, or lose a sale?" is a question for Priya. So ask it in her language:

> "In the busiest minute we can be a hundred percent sure of the stock, then the page takes two seconds. Or we answer at once, and at most one customer in a thousand gets a sorry e-mail with a voucher. Which one do you want?"

Priya: "For the console: sure. For kitchen things: at once. We have always one more in a store somewhere."

You see: **not the system is consistent or available. Each piece of data has its own answer.**

## Meridian's list

| Data | May be how old? | Why |
|---|---|---|
| Product text, picture | 1 hour | nobody is harmed |
| Price on the page | 5 minutes | but the price at paying is the true one. If it changed, we ask |
| "Only 3 left" | 10 seconds | a hint, not a promise |
| The reservation when paying | 0 | a transaction in one place |
| My own order | 0 for me | I have just made it |
| Chart for management | 5 minutes | nobody decides by the second |

This table is worth more than any drawing of boxes. It tells you what may go into the cache, what may come from a copy, and what must go to the original. Make it with the business, line by line, in half an hour.

## Read your own writes

The minimum that people expect: **what I have done, I can see**. If I buy something and my order list is empty, I buy again. All others may see it a second later.

You did this in Module 4, by the way: the screen showed the new state at once, and asked the server afterwards.

## Work across two systems

Paying: reserve stock (our database), charge the card (the payment partner), order the pickup (SwiftShip). A transaction over three companies does not exist.

So you do it in steps, and for each step you know the **step back**:

| Step | If something fails later |
|---|---|
| reserve the stock | release it |
| charge the card | refund it |
| order the pickup | cancel it |

This is called a **saga**. Each step is safe to repeat, each has a counterpart, and the state is saved in between. You built one in Module 6 without knowing the name: the refund workflow.

Order the steps cleverly: what is easy to take back comes first, and what is hardly possible to take back, last.

## The sentence of the engineer

> "It is slower, but right."
> "It is faster, and wrong one time in a thousand."

Both are good designs. Bad is only the design in which nobody has said which of the two it is. Write it down, with a name behind it.

## Try it

Take an app from your phone, for example for food or for trains. Find one place where it shows you something old on purpose, and one where it makes you wait until it is sure. Would you decide the same way?

## What goes wrong

- **"Everything must be exact."** Then you pay for the chart as much as for the money.
- **"Eventually" without a number.** After a second or after a day? Measure the delay and set an alarm.
- **The step back is missing.** "We refund by hand" works for three cases, not for 300.

## Remember

- If the line breaks: right or available. Somebody from the business decides.
- Each piece of data gets its own answer: how old may it be?
- For work across companies, each step needs its step back.

## Check yourself

**1. Who decides if you rather sell one too many or refuse a sale?**

<details>
<summary>Answer</summary>

The business. You explain the choice in its language, with numbers, and write down the answer.

</details>

**2. What does "read your own writes" mean?**

<details>
<summary>Answer</summary>

Whoever has just changed something sees the change at once, also if others see it a moment later.

</details>

**3. What is a saga?**

<details>
<summary>Answer</summary>

A process of several steps in different systems, in which each step has a counterpart that takes it back.

</details>

Next: [Lesson 7.8, The dress rehearsal](08-the-dress-rehearsal.md)
