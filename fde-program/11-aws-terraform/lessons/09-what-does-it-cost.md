# Lesson 11.9: What does it cost?

*Reading: 11 minutes. You need: lesson 7.2 (estimating), and Excel or LibreOffice.*

Daniel Fernandes, the CTO, gives you ten minutes. "It looks good. What will it cost, what will it cost in November, and what are you *not* telling me?"

Most engineers now say "it depends". It does. But he asked for a number.

## One number, and what is behind it

Open `project/cost/meridian-cost-model.xlsx`. The answer is on the first page (training data, prices of December 2026):

| | US dollars | Rupees |
|---|---|---|
| One lab afternoon, everything switched on | 0.55 | 49 |
| **A normal month** | **906** | **81,581** |
| The Black Friday week | 1,040 | 93,621 |
| The AWS bill for **one order** | 0.0015 | **0.13** |

The last line is the one for the meeting. Nobody can feel whether 906 dollars are much. "Thirteen paise per order, and an average order is worth 6,700 rupees": everybody understands this.

![Where the money goes](../images/cost.png)

## How it is built

Three sheets, three questions:

- **Inputs:** what do we assume? Each number has a source in the last column. "Module 3, load test." "Priya, in the interview." And sometimes, honestly: **"A guess. Ask Harish."**
- **Prices:** what does AWS charge? Each price has a page and a **date**. A price without a date is a rumour.
- **Cost:** nothing but formulas. Change an input, and all follows.

The guesses are the most valuable part. When you show the model, somebody says: "20 hours of work per month? Never. It is 60." You have just learned more than in a week of reading.

## Four surprises

**1. The database is the biggest item, not the servers.** 27 percent against 23. If you want to save, begin there.

**2. In the Black Friday week, the biggest item is CloudFront.** 495 of 1,040 dollars, for 302 million requests. Each request costs almost nothing. "Almost nothing" times 302 million is a new laptop. There are fixed-price plans for this.

**3. Mumbai is not simply "a little more".** Servers cost 5 percent more, the database **42 percent**. Together about 136 dollars per month. Perhaps the client needs it for the law, or for speed. Then it is a good price. But it must be a decision.

**4. The way out.** Two NAT gateways cost 68 dollars per month, and in many accounts nobody knows what they are for.

## The conversation

Never bring one price. Bring decisions, each with two ways. The sheet *Decisions* has eight of them:

> "A second copy of the database costs 134 dollars per month. One minute without orders costs us about 207 dollars. So it pays for itself if it saves 0.6 minutes of standstill per month. I recommend it."

> "With one NAT gateway instead of two, we save 33 dollars. If its zone fails, the servers in the other one cannot fetch updates. I would accept that."

Look at the form: what it costs, what you get, what can happen, **what I recommend**. Then be quiet. It is his decision.

And what are you not telling him? Say it before he asks: the taxes, the payment provider, the people. In our model the people are 30,000 rupees per month, more than a third of the AWS bill, and they are on no invoice of Amazon. That is also the reason why "we run the database ourselves, it is cheaper" is usually wrong.

## Not paying for nothing

- **Sleeping test systems.** A test place that runs only 10 hours on working days costs 30 percent.
- **A promise for a year** saves about 28 percent on servers. First run it for two months. Then you know what to promise.
- **`leftovers.py`** at the end of each lab. The most expensive server is the one that nobody remembers.

## Try it

Grace Thomas calls: "Your 6,700 rupees are nonsense. That is the average of your training data. The real average order is 1,450 rupees." Change the yellow cell. What becomes of the sentence about the second copy? Is your recommendation still right?

## What goes wrong

- **Prices from memory**, or from a blog of 2022. Look at the page of AWS on the day of the meeting.
- **False precision.** "906.45 dollars" says to an experienced person: this one has never seen a bill. Say "about 900".
- **Only the good month.** Always show the expensive week, too.

## Remember

- Give a number per order, not only per month.
- Each price has a source and a date, and each guess says that it is one.
- Bring two ways and a recommendation. The client decides.

## Check yourself

**1. Why does the column "source" belong in the model?**

<details>
<summary>Answer</summary>

So that others can check it, and so that everybody sees which numbers are guesses. The discussion then goes about the right cells.

</details>

**2. Daniel says: "Cut it by a third." What do you do?**

<details>
<summary>Answer</summary>

Show what can be left out, and what happens then: the second copy of the database, one NAT gateway, a promise for a year. He chooses the risk, not you.

</details>

**3. Which cost is missing on every AWS bill?**

<details>
<summary>Answer</summary>

The time of the people who look after it.

</details>

Next: [Lesson 11.10, The big one](10-the-big-one.md)
