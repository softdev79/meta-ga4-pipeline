# Lesson 5.9: Show it on Thursday

*Reading: 10 minutes. You need: lesson 5.8.*

It runs on your laptop. Daniel writes: "The board wants to see it on Thursday. And one more idea of theirs: could it pay out the small refunds by itself?"

Two jobs then: it must live somewhere, and you must show it well.

## Where it lives

![The copilot in AWS](../images/aws.png)

Sofia's team asks perhaps 600 questions a day, mostly between ten and six. A server that waits all night is wasted money. So we take **AWS Lambda**: your code sleeps, wakes up for a question, and you pay for the milliseconds.

| Part | Job | Price for 600 questions a day |
|---|---|---|
| Lambda | runs our code | inside the free amount |
| S3 | keeps the policies, with all old versions | less than one cent |
| S3 Vectors | searches, words and meaning | a few cents |
| Bedrock, Nova Micro | writes | about 0.50 USD per month |

Daniel allowed 40,000 rupees per month. You need less than 100. Say it with a serious face.

The dashboard needs no change. CloudFront passes `/copilot/*` on to the function, as it already does for `/api/*`.

## Changing a policy without a programmer

Sofia changes a text file and uploads it. When everything is ready, she uploads the small file `publish.txt`. This starts the reading, for **all** files together. If a file is broken, the old index stays and an alarm rings. Half a new policy never goes live. You know this thought: data first, manifest last.

## Who watches the bill?

- a login before each question, and at most 30 questions per minute and person
- at most 400 tokens per answer
- the price of **each answer** in the log, and an alarm at 0.50 USD per day

A supplier once could not tell Daniel what one answer costs. You can, to six decimal places.

## Ten minutes in front of the board

A demo is not a tour of the functions. It is a story with one person in it. Ours:

1. **The problem, 1 minute.** "In October Meridian paid 3,400 rupees for an opened speaker, because somebody guessed." No slide.
2. **A real question, 2 minutes.** Sofia types it herself, not you. Show the source and open it.
3. **A question that it cannot answer, 1 minute.** "Do you offer a student discount?" It says no. "This is the difference to the chatbot of two years ago."
4. **An attack, 1 minute.** Let somebody from the board try one.
5. **The numbers, 2 minutes.** On questions it had never seen: 76 percent right, in most other cases an honest "I do not know". What is not good yet. The price per month.
6. **What you need, 1 minute.** "Five people for four weeks, and Sofia for one hour per week."

**Show the limit yourself, before somebody finds it.** This is the moment when people begin to trust you. A demo in which everything works makes experienced people nervous.

And have a plan B: a recorded video, and the offline version. The network of the meeting room always fails.

## "Could it pay the refunds?"

Grace has said: a person signs, always. So do not say "difficult", and do not say "yes, up to 500 rupees". Say:

> "Refunds are the next project. There the machine prepares, and a person approves. Today it finds the rule."

You have not said no. You have put the wish in an order. That is Module 6.

## The first four weeks

Give it to five people, two of them doubters. Sit next to them on the first day. Ask every Friday for three answers that were bad. Repair one thing each week, and tell everybody whose idea it was. After that you do not have to sell it any more. They will.

## Try it

Write the first sentence of your demo. It must have a person, a day and a number in it. Say it aloud to somebody who knows nothing about computers. Do they want to hear the second sentence?

## What goes wrong

- **You begin with the architecture.** The board hears "vector" and looks at its telephones.
- **"It is 96 percent right."** You know why this is not true.
- **Launch for everybody on Monday.** The first bad answer goes through the WhatsApp group in five minutes.

## Remember

- Pay for questions, not for waiting.
- In the demo: a person, a real question, an honest limit, a number, a wish.
- Start with five people and two doubters.

## Check yourself

**1. Why does Sofia upload `publish.txt` at the end?**

<details>
<summary>Answer</summary>

So all changed policies go live together. Without it, the index could be half old and half new for a moment.

</details>

**2. A member of the board asks: "How often is it wrong?" What do you say?**

<details>
<summary>Answer</summary>

The number from the questions it had never seen, what happens in the other cases, and how you will know it in four weeks. Never "practically never".

</details>

**3. Why do you want doubters among the first five?**

<details>
<summary>Answer</summary>

They find the mistakes, and when they are convinced, everybody else believes them.

</details>

You have finished the lessons. Go on with the [labs](../labs/) and then the [project](../project/README.md).
