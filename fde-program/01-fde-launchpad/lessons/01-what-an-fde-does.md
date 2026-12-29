# Lesson 1.1: What a Forward Deployed Engineer does

*Reading: 10 minutes. You need: nothing.*

It is Monday, ten past nine. You stand at the reception of **Meridian Retail** in Pune: 42 shops, three warehouses, about 1,100 people. Priya Raman, who runs operations, shakes your hand and says: "I cannot see my own orders. Can you build us a screen?"

A normal developer asks: "Which columns should it have?"

You ask: "How do you find out today that an order is late?"

That second question is the job.

## One job between four others

A **Forward Deployed Engineer** (FDE) is an engineer who works inside a customer's company until a problem there is really solved. The name comes from the army: people who are sent forward, close to where it happens. The software company Palantir made the role known. Today many AI companies hire for it, because an AI model alone does not solve anything. Somebody has to connect it to old databases, strict rules and busy people.

| | Asks | Is finished when | Leaves behind |
|---|---|---|---|
| Software engineer | How do we build this well? | the ticket is closed | code |
| Consultant | What should this company do? | the report is delivered | slides |
| Sales engineer | Can our product do that? | the contract is signed | a demo |
| **FDE** | What is the real problem, and is it gone? | the customer works differently | working software, and the papers that explain it |

You need a little of all four. But the last column is what people pay you for.

## The loop

Every project in this program walks the same way.

![The loop of a Forward Deployed Engineer](../images/fde-loop.png)

1. **Discovery.** You find out what hurts, whom it hurts and what it costs. You ask, you watch, you look into the data.
2. **Design.** You choose the smallest plan that removes the pain, and you say what you leave out.
3. **Build.** Working software in small steps. Something can be seen in the first week.
4. **Deploy.** Real users, real data, and a way back if it goes wrong.
5. **Present.** You show the people who pay what has changed, in their words and in numbers.
6. **Records.** You write down what you learned, for the next engineer and for your own product team at home. Most people skip this step. Good FDEs do not.

You will walk this loop with Meridian for 13 modules. In Module 14 a new client comes, and you walk it alone.

## Why it is hard

Not because of the code.

- **You are a guest.** The server belongs to Harish. He was there before you, and he is called at night when it breaks. You need his yes.
- **People tell you what they believe.** In this module somebody tells you that the data is clean. You will count 238 broken orders in it.
- **The wish changes.** It has to, because people understand their problem better while they see your work.
- **You need enough of everything.** A little networking, a little database, a little law, a little patience. Nobody knows all of it on the first day. You learn to find out fast, and to say "I do not know yet, I will tell you on Thursday".

## A story that happens every year

*Invented, but every engineer knows one like it.* A hospital asks for a chatbot, so that patients can book appointments. The team builds a very good chatbot in ten weeks. After a month, eleven people have used it. The patients of this hospital are 68 years old on average. They do not chat, they call. And they do not call to book. They call to ask which papers they must bring.

A page with a list of papers, printed on the back of the appointment card, would have saved most of the calls. It takes one afternoon. Nobody had asked what the callers want.

The team did not write bad code. They solved a problem that nobody had.

## Is this a job for you?

Say yes if you like this:

- to see your work used next week, not next year
- to talk with people who do not know what an API is, and to be understood
- to open an ugly old system and find out how it thinks
- to be the first person they call when it breaks

Say no if you want to do one thing very deeply, in silence, for years. That is also a good job. It is a different one.

## Remember

- An FDE is finished when the problem is gone, not when the code is written.
- The loop: discovery, design, build, deploy, present, records.
- The first answer to "Can you build us a screen?" is a question.

## Check yourself

**1. A customer asks for a dashboard with 14 charts. What do you do first?**

<details>
<summary>Answer</summary>

You ask what they do today when something goes wrong, and which decision they want to make with the dashboard. Perhaps one chart is enough, perhaps none.

</details>

**2. What is the difference between an FDE and a consultant?**

<details>
<summary>Answer</summary>

Both find out what the problem is. The consultant delivers a recommendation. The FDE builds the solution, runs it with real users and stays until it works.

</details>

**3. Why is "Records" part of the loop?**

<details>
<summary>Answer</summary>

Because the next engineer must not learn everything again, and because the product team at home only hears from you what customers really need.

</details>

*Interview questions for this lesson: `python -m interview --module 1` in [Module 14](../../14-capstone-hiring/project/).*

Next: [Lesson 1.2, Ask before you build](02-ask-before-you-build.md)
