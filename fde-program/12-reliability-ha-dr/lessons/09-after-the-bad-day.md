# Lesson 12.9: After the bad day

*Reading: 11 minutes. You need: lessons 12.7 and 12.8.*

Tuesday, 21:10. Orders fail. By 21:55 everything works again. On Wednesday at nine you all sit in one room, tired. Daniel comes in and asks: "Who was it?"

What happens in the next ten seconds decides whether you will ever hear the truth again.

## During it: three hats

In an emergency everybody runs in the same direction, and nobody talks to the customer. So give out hats. With two people, one wears two.

- **The leader** decides, asks, keeps the overview. And does *not* type. Whoever types sees only one screen.
- **The hands** look and repair, one thing at a time, and say aloud what they are doing.
- **The voice** tells the others: every 30 minutes one message to Priya and Sofia, also when there is nothing new.

A good message has three sentences: "Since 21:10 customers cannot order. We are working on the database. Next message at 22:00." No guesses about the cause. No "soon".

And write down everything with a time. In the chat is enough. Tomorrow you will not remember it.

**First stop the pain, then look for the cause.** Going back to the last release at 21:15 is better than understanding everything at 23:00.

## Afterwards: not who, but how

Somebody typed the wrong command. Good. Now ask the next question: *why was that possible?*

- Why did the window for "test" look exactly like the one for "live"?
- Why could one single person do that, without a second one?
- Why did it take 20 minutes until somebody noticed?

People make mistakes, today and always. If "be more careful" is the measure, it will happen again, to somebody who is afraid to say so. A report without a guilty person is called **blameless**. That is not politeness. It is the only way to hear the facts.

So your answer to Daniel is: "One of us pressed the key. Each of us could have been the one. Let me show you why it was possible, and what we have changed since this morning."

![From accident to repair](../images/after.png)

## The report

Two pages, within three days. The [template](../templates/post-incident-review.md) has these parts:

1. **What happened**, in three sentences that Priya understands
2. **The damage**: how long, how many customers, how many orders, how much of the budget
3. **The clock**: a list with times. When did it start, when did we notice, when did it end?
4. **Why?** Several causes, there is never only one. Ask "and why was that?" until you reach something that you can change
5. **What went well**, and where we were only lucky
6. **What changes**: at most five things, each with a name and a date

Look at two spans in the clock. *Start until noticed*: better alarms. *Noticed until repaired*: better runbooks, faster ways back. Often the first one is the longer one.

In our [filled-in example](../templates/examples/post-incident-review-payments.md), nobody could pay for 34 minutes. The cause was a certificate. The interesting part is that a warning had been sent four weeks before, into the folder with more than 11,000 unread mails.

## The plan for the worst day

All answers of this module end in one document, the **disaster recovery plan**. Not 80 pages that nobody opens. Four or five, with a table on the first one:

| If this happens | We do | Back after (measured on) | Lost |
|---|---|---|---|
| One program dies | nothing, Kubernetes does it | 5 s (12 Oct) | nothing |
| The server dies | `apply -replace` | 9 min (12 Oct) | agent notes of one hour |
| Somebody deletes orders | restore beside it, runbook 4 | 41 min (15 Oct) | up to 5 min |
| The region dies | build in us-west-2, runbook 6 | 3 h 10 (*estimated*) | up to 24 h |

(The numbers are an example. You will put your own in.)

The most important column is the third one, and in it the word in brackets. **A number with a date is a fact. A number without a date is a wish.** Mark the wishes. Clients trust a page with one honest "estimated" more than a page full of nines.

And one question at the end: where is this plan when everything is down? If only on the server: print it.

## Try it

Think of the last thing that went wrong for you, a missed train or a broken phone. Write the clock, then three times "and why was that?" Where could you change something so that it does not depend on your being careful?

## What goes wrong

- **"Human error" as the cause.** This is where the report begins, not where it ends.
- **Twenty measures.** Nobody does them. Three with a name and a date are worth more.
- **The report stays in a drawer.** Read it aloud to the other teams. It is the cheapest training there is.

## Remember

- Leader, hands, voice. The leader does not type.
- Ask how it was possible, not who it was.
- Numbers with a date are facts. Everything else is a wish.

## Check yourself

**1. After ten minutes you have a guess about the cause, and a way back to the last release. What first?**

<details>
<summary>Answer</summary>

Go back. First stop the pain. The logs are still there tomorrow.

</details>

**2. What do you write to Priya when there is nothing new?**

<details>
<summary>Answer</summary>

Exactly that, and when the next message comes. Silence makes people nervous, and then they call the person who is repairing.

</details>

**3. The report ends with: "All colleagues have been reminded to be careful." What is missing?**

<details>
<summary>Answer</summary>

A change that works also when somebody is tired: a second pair of eyes, another colour for live, a right that is taken away, a test.

</details>

You have finished the lessons. Go on with the [labs](../labs/) and then the [project](../project/README.md).
