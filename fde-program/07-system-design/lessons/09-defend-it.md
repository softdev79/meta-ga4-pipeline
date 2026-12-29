# Lesson 7.9: Defend it

*Reading: 12 minutes. You need: all lessons of this module.*

Thursday, 15:00. Priya, Daniel, Harish and Grace sit at one table. You have 30 minutes. You want money, six weeks, and a decision.

The best design of the world is worth nothing if it does not survive this room. As an FDE you will be here more often than in front of your editor.

## The document comes before the meeting

A **design document** is not a report about a decision. It is the tool to find one. Send it two days earlier. Five pages at most:

1. **The problem**, one paragraph with the number: 50 times for one day.
2. **What it must do, and what it need not.** With the list from lesson 7.7.
3. **The envelope.** All numbers, each with its source.
4. **The design.** One picture, one page.
5. **What else we considered**, and why not.
6. **What can go wrong**, and what happens then.
7. **Cost, time, and how we get there step by step.**
8. **Open questions.** Each with a name and a date.

Number 5 is the heart. A design without alternatives is not a decision, it is an opinion. Harish will ask "Why not simply a larger server?" anyway. If the answer already stands there, with numbers, you have won his trust.

Use the [template](../templates/design-doc.md), and read our [example](../templates/examples/design-doc-black-friday.md).

## Small decisions, written down

In two years somebody asks: "Why on earth is there a queue?" All those who knew have left. So for each important decision you write half a page, an **ADR** (architecture decision record): what was the situation, what did we decide, what does it cost us. And: *when would we decide differently?*

"We do not shard. If we write more than 2,000 rows per second, or have more than 2 TB, we look again." This sentence saves a future team months.

## In the room

**Begin with the end.** "We recommend a cache, a queue and a limit in front of the backend. It costs about 1,000 dollars more in November and takes six weeks. We need your yes today, because the freeze is on 12 November." Now everybody knows what the next 25 minutes are about.

**One picture.** Not the one with 40 boxes. Today, and the new one, with the three new pieces in orange.

![What changes](../images/redesign.png)

**One number for each person.** Priya: 100 percent of the orders accepted in the rehearsal, even when the backend was away. Grace: the bill. Harish: how many new things does his team have to look after at night? Daniel: what else can we do with it later?

## The questions that always come

| Question | What it really means | A good answer |
|---|---|---|
| "Why not simply larger servers?" | Is this too complicated? | "We calculated it: 26 instead of 2, and an outage would still lose orders." |
| "What if it is a hundred times?" | Have you thought of the edge? | "Then some visitors see 'please wait'. No order is lost." |
| "What is the weakest point?" | Are you honest? | "The payment partner. Its limit is 50 per second. We have it in writing." |
| "And if the cache fails?" | Have you gone through all boxes? | "The limit protects the backend. Pages are slower, paying works." |
| "How do we get back?" | Is it a trap? | "Each piece has a switch. We go back in a minute." |

And the most important answer of all: **"I do not know. You will have it by tomorrow noon."** Say it once, and keep it. After that people believe the rest as well.

## When somebody is against it

Harish: "We already tried a cache in 2019. It was a disaster."

Do not defend yourself. Ask: "What happened?" He tells you: old prices for a whole day, because nobody could empty the cache. A real reason, and it is not in your document. You write it in: *TTL of 5 minutes, and a button to empty it.* Now it is a little bit his design, too.

Resistance is information. The people who are against it often know the system best.

## Disagree, decide, go

At the end you need three sentences: what was decided, who does what until when, and what would make us stop. Send them on the same evening, in ten lines. What is not written down was not decided.

## Try it

Explain the redesign to somebody who does not work with computers, in two minutes. No words such as cache or queue. (Try it with the restaurant.) If they can tell you afterwards *why* it is done, you are ready for Thursday.

## What goes wrong

- **You hide the weak point.** Somebody finds it, and from then on they look for the next one.
- **Three designs and "What do you think?"** You are the expert. Recommend one.
- **You win the discussion and lose the person** who has to run the thing at night.

## Remember

- The document finds the decision. Alternatives are its heart.
- Begin with the recommendation, the cost and the date.
- Resistance is information.

## Check yourself

**1. What belongs into an ADR besides the decision?**

<details>
<summary>Answer</summary>

The situation, the price of the decision, and when one would decide differently.

</details>

**2. "What if it is a hundred times and not fifty?" What do they want to hear?**

<details>
<summary>Answer</summary>

What happens at the edge: it gets slower and turns some people away, but it does not lose orders. Not "that will not happen".

</details>

**3. Harish is against the cache. What is your first sentence?**

<details>
<summary>Answer</summary>

A question: "What happened in 2019?" He knows something that is not in your document.

</details>

You have finished the lessons. Go on with the [labs](../labs/) and then the [project](../project/README.md).
