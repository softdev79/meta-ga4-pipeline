# Lesson 5.1: The robot they asked for

*Reading: 10 minutes. You need: Module 1, lesson 1.4 about good questions.*

An e-mail from Daniel, the CTO:

> "The board has seen a demo of an AI assistant and wants one for customer support. Like ChatGPT, but for us. You have six weeks."

This is the most common request of our time, and the most dangerous one. It names a **solution** and no **problem**. If you start to build now, you will show something nice in six weeks, everybody claps, and in spring nobody uses it.

A study from MIT in 2025 said that 95 percent of the AI pilots in companies brought no measurable result. People argue about how they counted. Nobody argues about the reasons: no clear problem, not part of the daily work, and nobody measured.

## Four people, four truths

You talk to four people for an hour. Compare what they say:

| | |
|---|---|
| **Daniel**, CTO | "Nine out of ten questions are 'where is my order'. It cannot be difficult." |
| **Sofia**, support | "Refunds and returns. Almost every second ticket, and each takes a quarter of an hour." |
| **Grace**, finance | "Wrong promises cost us 180,000 rupees last quarter." |
| **Meera**, security | "The question may go to a model. The customer may not." |

Daniel and Sofia cannot both be right. So you do what you learned in Module 1: you look into the data. 900 tickets later:

- 48 percent are about refunds and returns
- they take 15 minutes in the middle, "where is my order" only 4
- 63 percent are not in English, and **nobody has mentioned it**

## The question that opens the door

You ask Sofia: "What is the worst thing that can happen in an answer?"

"A wrong promise. Last month somebody promised the full price back for an opened speaker, 3,400 rupees. We paid, because we had said it."

Now you know more than from ten pages of requirements. For Meridian, a wrong answer is much worse than no answer. That one sentence decides how you build it.

And then the question that nobody likes to ask: "What else should I have asked you?"

"My team thinks that the machine takes their jobs."

If you do not talk about it, they will not use your copilot, however good it is.

## The problem in one breath

> Almost half of all tickets are about refunds and returns. Each takes 15 minutes, because the rules are spread over ten documents and a WhatsApp group. So people guess, and wrong promises cost about 180,000 rupees last quarter.

Who, what, how much, why. No word about AI. You read it aloud to Sofia. She says: "Yes. That's it." **Now** you may think about a solution.

## The smallest useful thing

- **For whom?** Sofia's team, not the customers. If it is wrong, a person notices before anybody gets hurt.
- **What does it do?** It finds the right rule and shows the sentence. It does not decide and it does not pay.
- **What if it does not know?** Then it says so. The chatbot of two years ago answered everything and was switched off after nine days.
- **Where?** In the dashboard that is open all day.

This fits on one page. The page is called **PRD-lite**, a small *product requirements document*. You find [a template](../templates/prd-lite.md) and [our finished one](../templates/examples/prd-lite-copilot.md).

## Try it

Lab 5.1 is this conversation. You talk to the four yourself, in the FDE Lab. Do it **before** you read the finished PRD.

## What goes wrong

- **You sell the tool.** "With vector databases we could …" Nobody has asked for that.
- **You believe the most senior person.** Daniel is clever, and he has never answered a ticket.
- **You collect wishes.** Ask for yesterday: "Show me the last difficult ticket."

## Remember

- A solution in the request means the problem is still missing.
- Ask what the worst mistake is. It decides the design.
- First version: a small group, a person between machine and customer.

## Check yourself

**1. Daniel says nine of ten tickets are easy. Sofia says something else. What do you do?**

<details>
<summary>Answer</summary>

Not vote. Take the tickets and count. Then show both of them the number, kindly.

</details>

**2. Why do the customers not get the copilot themselves in the first version?**

<details>
<summary>Answer</summary>

A wrong answer becomes a promise. With support staff in between, somebody sees it first. When the numbers are good for some months, you can talk about more.

</details>

**3. What is missing here? "We need an AI because the support is slow."**

<details>
<summary>Answer</summary>

How slow, for which questions, and why. Perhaps a better search on the shared drive would solve it.

</details>

Next: [Lesson 5.2, A very well-read stranger](02-a-well-read-stranger.md)
