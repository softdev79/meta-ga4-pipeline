# Lesson 12.8: Break it yourself

*Reading: 10 minutes. You need: lesson 12.5.*

Your school had fire drills. Everybody walked down the stairs, slowly, giggling. Nobody believed that there was a fire. But everybody knew afterwards which door was locked.

A **game day** is a fire drill for a system. You break something on purpose, on a Thursday at 11, with everybody awake and coffee on the table. Because it will break anyway, and then it chooses the time.

## A sentence before the hammer

It is not about chaos. It is an experiment, and an experiment begins with a sentence:

> **We believe:** if the database dies, there are no orders for less than 30 seconds, and then everything is back without a person.

Write it down *before*. Otherwise everybody says afterwards: "Yes, I expected that."

If you already know that it will go badly, do not do the experiment. Repair first. You break only things that you believe will hold.

## Our game day

`gameday.py` lets customers walk through all five doors of Meridian, five times per second each, and then breaks something:

| We broke | What the customers noticed | As we believed? |
|---|---|---|
| One of two backends | nothing | yes |
| The only copilot | copilot away for 2 to 4 seconds | yes |
| The database | no orders for 5 seconds | yes |
| The shipping partner | nothing | yes |
| The line to the database, for 20 seconds | first try: 45 seconds dark | **no** |
| All processors taken by a greedy neighbour | slower, up to 1 second, no errors | yes |
| The whole server, off and on | website 11 seconds, orders 13 seconds | yes |

![A sentence, a hammer, a clock](../images/gameday.png)

## The one that surprised us

Number 5 is the reason why we do this at all. The line was cut for 20 seconds. The shop was dark for 45. Where did the other 25 come from?

Our backend looked for the database when it started, found nothing, and gave up. Kubernetes started it again. It gave up again. And Kubernetes waits longer after each failure: 10 seconds, 20, 40. So after the line was back, everybody waited politely for the next attempt.

Nobody would have found this by reading. Each part did the right thing, and together it was wrong. We changed one rule: the backend now stays alive, says "not ready", and keeps looking. Second try: 20.6 seconds of darkness for a cut of 20, no restarts.

A second surprise was about the tool itself. At first, the experiment "cut the line" gave **3** seconds of darkness. Everybody was happy. But 3 is less than 20, so how could that be? Our knife was blunt: we had added a rule "nobody may enter" next to the rule "the backend may enter". But rules in Kubernetes only *allow*. Nothing had been cut. **Be suspicious of good news too.**

## The rules of the game

1. **First everything must be healthy.** Never start with a sick system.
2. **One change at a time.** Otherwise you learn nothing.
3. **Know the way back** before you swing the hammer. Say it aloud.
4. **A limit.** After two minutes we stop, whatever happens.
5. **Somebody only watches and writes**, with a clock.
6. **Everybody knows about it.** Sofia's team, too. A secret game day is an attack on your own colleagues.

Start on your own computer. Then the test place. Live comes last, on a quiet morning, and only when the budget of errors allows it. Many teams never do it in live, and still learn 80% of it.

We learned rule 4 the hard way. Our first "greedy neighbour" also ate all the memory, and the whole computer froze for 54 seconds. The experiment must be able to break the shop, but not your own hands.

## People are part of the system

The nicest game day needs no computer at all. Five people at a table, and one says: "It is 21:10. The phone rings: nobody can pay. What do you do?" Then you play through it. After ten minutes you know that nobody has the number of PaySwift, that only one person has the key, and that he is on a plane.

This is called a **table-top exercise**. It costs an hour. Do it with every client.

## Try it

Write a sentence "We believe …" about something on your own laptop. For example: "If I pull out the network cable while a file is being uploaded, …" Then try it.

## What goes wrong

- **A demonstration instead of an experiment.** You only break what is certain to hold. Nice pictures, nothing learned.
- **A list of 14 findings, and nobody has time.** Take the most important two. Repair them. Do the same experiment again.
- **Once and never again.** The system changes each week. Four times a year is a good rhythm.

## Remember

- Write down what you believe before you break it.
- Healthy first, one change, a way back, a time limit.
- A surprise is the result you came for.

## Check yourself

**1. The team is sure that the shop will break down in the experiment. Do you do it?**

<details>
<summary>Answer</summary>

No. You would learn nothing new. Repair it first, then prove that it holds.

</details>

**2. The experiment shows much less damage than expected. Are you glad?**

<details>
<summary>Answer</summary>

First suspicious. Perhaps nothing was really broken. Check that the hammer hit something.

</details>

**3. What do you need for a table-top exercise?**

<details>
<summary>Answer</summary>

A table, the people who would really be called, and somebody with a story. One hour.

</details>

Next: [Lesson 12.9, After the bad day](09-after-the-bad-day.md)
