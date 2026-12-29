# Lesson 13.1: Think like a thief

*Reading: 10 minutes. You need: the drawing of Meridian from Module 7 or 11.*

Meera Nair is responsible for security at Meridian. She is friendly, she has a green pen, and nothing goes live without her signature. In the first meeting she asks one question: "What could go wrong?"

"Hackers?" you say.

"Which ones? What do they want? How do they get in? What do they do then?"

Silence. She gives you the pen. "Draw it."

## You cannot protect everything

Imagine that somebody asks you to make a house safe. You could buy the most expensive lock in the world. And the thief comes in through the kitchen window.

Security is not a pile of locks. It starts with four questions:

1. **What are we building?** One drawing, with all doors.
2. **What can go wrong?** For each door: who could come, and do what?
3. **What do we do about it?** Repair, make harder, notice early, or accept.
4. **Was it enough?** Try it.

This is a **threat model**. The name sounds like the military, but it is one drawing, one table and two hours. You have the [template](../templates/threat-model.md).

## The lines where trust changes

Take your drawing of Meridian and a red pen. Draw a line at each place where data goes from somebody you trust less to somebody you trust more:

![Where trust changes](../images/trust-lines.png)

Each time an arrow crosses a line, somebody could lie. The browser says "I am Arjun". The e-mail says "refund this order". The file says "I am a picture". **Thieves work at the lines**, so this is where you check.

One line is easy to forget: the one around the AI. Everything that a customer has written, and that the copilot reads, comes from outside. You learned this in Module 6.

## Six questions for each arrow

Nobody has good ideas in front of an empty table. So use a list that others have made. The first letters give the word **STRIDE**:

| | Somebody could … | At Meridian | What helps |
|---|---|---|---|
| **S**poofing | say to be somebody else | log in as Arjun | passwords, second factor, tokens |
| **T**ampering | change something | lower the price on the way | encryption, checking on the server |
| **R**epudiation | say "it was not me" | a refund that nobody has made | a log of who did what |
| **I**nformation disclosure | read something | the invoices of others | "is this yours?" at each request |
| **D**enial of service | block it for all | a million logins per minute | limits, CloudFront |
| **E**levation of privilege | get more rights | a supplier becomes staff | small rights, roles from our own database |

Walk along each arrow with the six questions. Most answers are "not possible here, because …". A few are "hm". The "hm"s are why you do it.

## What is worth a repair?

You will find thirty things. For each one, give two numbers from 1 to 3: **how easy** is it, and **how bad** would it be? Multiply them.

- 9 and 6: repair before the go-live
- 3 and 4: on the list, with a name and a date
- 1 and 2: write it down and accept it

"Somebody steals the disk out of the data centre of Amazon" is terrible and nearly impossible: 3. "Somebody tries the passwords of suppliers from a list" is easy and bad: 9. Most break-ins are not clever. They use what was left open.

## Who are the thieves?

Not a man in a dark hood. In the order of how often you will meet them:

- **Programs** that look at every address of the internet, all day, for anybody's open door. They do not know who Meridian is.
- **People who want money**: your customer list to sell, your computers to earn digital money, your data as a hostage.
- **Colleagues**, most of them by accident. Somebody sends a file to the wrong person, or puts a key on GitHub "to finish it at home".
- **A competitor or a state.** Rare for a kitchenware shop.

Build against the first three. If you defend against a state and forget the open test server, the program finds it before lunch.

## Try it

Take the arrow "customer writes to the copilot". Ask all six questions, and give two numbers to each answer. Which one has the highest product?

## What goes wrong

- **A model that nobody opens again.** Change it with the drawing: a new arrow means six new questions.
- **Only outside.** Half of the damage starts with a real login.
- **Only technology.** "Somebody calls Kavya and says that he is Daniel" needs no computer at all.

## Remember

- Four questions: what do we build, what can go wrong, what do we do, was it enough?
- Look where trust changes, with six questions for each arrow.
- How easy times how bad. Accepting is allowed, if it is written down.

## Check yourself

**1. Meera asks: "Are we safe?" What is a good answer?**

<details>
<summary>Answer</summary>

"Against this, this and this, and we tried it on this date. These three things we accept, because …" Nobody is simply safe.

</details>

**2. The dashboard hides the button "refund" for the support team. Which of the six is still open?**

<details>
<summary>Answer</summary>

Elevation of privilege. The browser is on the other side of the line. The server has to check the right again, because the request can be sent without the button.

</details>

**3. A risk has the numbers 1 (hard) and 3 (very bad). What do you do?**

<details>
<summary>Answer</summary>

Write it down, with a reason, a name and a date when you will look again. If a cheap measure exists, take it. But the nines and sixes come first.

</details>

Next: [Lesson 13.2, Ten holes in one weekend](02-ten-holes-in-one-weekend.md)
