# Lesson 8.7: Rent or own?

*Reading: 11 minutes. You need: lesson 8.6.*

A bus with 16 seats. How do you run it?

- **A taxi:** one person at a time. Nobody waits for others, and 15 seats are empty.
- **A coach:** wait until 16 people are there, then drive. Nobody gets off before the last stop.
- **A city bus:** it always drives. Whoever wants gets on, whoever has arrived gets off, and the next one takes the seat.

## Sixteen readers, one card

You know from the last lesson: for each token the whole model is read. But if it is in the hand anyway, it can write the next token for 16 people at the same time. This is **batching**. We simulate two minutes in which 354 questions arrive:

```text
way of working                      minutes  tokens/s  first word p50 s   complete p50 s
one after the other                    19.7        35             539.9            541.8
groups of 16, start together            4.7       145              77.1             81.7
join at any time, up to 16              2.7       255              14.4             20.7
the same, 600 shared tokens kept        2.2       313               0.1              3.9
```

![The same card, four ways of working](../images/batching.png)

The same card. The same model. From nine minutes of waiting to a tenth of a second.

Line three is the city bus, **continuous batching**. Line four is the trick from lesson 8.5: 600 tokens at the beginning are the same for everybody, and are only read once.

You do not have to program this. Programs such as vLLM do it. But you must know it, because somebody will say "We tested the model on our card, it does 35 tokens per second". Then you ask: "With how many people at once?"

## The calculation

So, an own card. The smallest useful one costs about 0.80 USD per hour, that is 588 USD per month, busy or not. And you need two, because one may break:

```text
answers per day    small model, per token  large model, per token  small model on own cards
200                                     0                       7           1,175 (2 cards)
4,000                                   6                     132           1,175 (2 cards)
40,000                                 58                   1,325           1,175 (2 cards)
400,000                               580                  13,248           2,938 (5 cards)
4,000,000                           5,796                 132,480         28,200 (48 cards)
```

Compare the first column and the last one, line by line. **The own card is never cheaper than the small rented model.** Not even at four million answers per day. How can this be?

A provider fills the bus. Day and night, people from all over the world. Your card sleeps while Pune sleeps, and must be large enough for Monday, ten o'clock.

And under the table stands: *not in this table are the people*. Somebody who looks after the cards at night soon costs more than the cards.

## When it is right all the same

The money is rarely the reason. These are:

- **The data must not leave the house.** A hospital, a bank, a ministry. Ask exactly, though: is it really forbidden, or has just nobody asked yet?
- **No internet.** A ship, a factory, a mine.
- **Your own trained model** that nobody rents out.
- **Compared to a *large* model** that you can replace with your own small one: from about 40,000 answers per day the table gets interesting.
- **Speed near the customer**, for example speech.

If none of them is true, rent. Meridian has 4,000 answers per day. Six dollars per month. Harish laughs, and the discussion is over.

## The cheapest answers

Before you buy anything, look at this order:

1. Do not ask a model at all. A rule in the code, a button, a search.
2. The answer is already there (cache).
3. A smaller model that passes the exam.
4. A shorter prompt. Fewer clauses, no novel at the beginning.
5. A shorter answer. Output costs four times as much as input.
6. **Batch at night.** What does not have to be ready at once is half the price at many providers.
7. Only then: own machines.

Between line 3 and line 5 many projects lose the larger part of their bill, without a customer noticing it.

## Try it

```bash
python -m serving batching
python -m serving cost
```

Then calculate your own case: 900 tokens in, 120 out, at 0.035 and 0.14 USD per million. What does **one** answer cost? (0.0000483 USD. For one dollar you get about 20,000.)

## What goes wrong

- **You compare your card at full load with the list price.** It will be at 10 percent.
- **"Open models are free."** The file is. The rest is not.
- **Prices from last year.** They have been falling quickly. Put the date next to each number.

## Remember

- One card serves many people at once, if somebody fills the seats cleverly.
- For most companies renting is cheaper. The good reasons for owning are others.
- First ask less, then smaller, then shorter.

## Check yourself

**1. Why is a full group ("coach") worse than joining at any time?**

<details>
<summary>Answer</summary>

People wait until the group is full, and the short answers wait for the longest one. The seats are empty until then.

</details>

**2. Why can a provider be cheaper than your own card?**

<details>
<summary>Answer</summary>

It has customers day and night, so its cards are always busy. Yours is paid for even when nobody asks.

</details>

**3. Name two good reasons for an own model.**

<details>
<summary>Answer</summary>

Data that may really not leave the house, places without internet, an own trained model, or very many calls that replace a large rented model.

</details>

Next: [Lesson 8.8, Fifty thousand neighbours](08-fifty-thousand-neighbours.md)
