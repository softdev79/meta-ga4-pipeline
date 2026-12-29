# Lesson 7.1: The envelope

*Reading: 11 minutes. You need: Module 3.*

Priya calls a meeting for 40 minutes. Two sentences are enough to make the room silent.

> "This year we do Black Friday together with the big brands. Marketing expects fifty times our normal traffic, for one day."

Harish says: "We need Kubernetes." Daniel says: "We need a bigger database." The person from the agency says: "Microservices." Everybody has an answer, and nobody has asked a question.

You take an envelope and write numbers on it. **System design is arithmetic first, and boxes second.**

## Three questions before the first box

1. **What must work, and what would be nice?** On that day the customer must see products, pay, and get a confirmation. Recommendations, order history and the nice chart can wait.
2. **How much, how fast, how many?** Not "a lot".
3. **What may be wrong, and for how long?** May a price be five seconds old? May an order be lost?

The first is called functional requirements, the others non-functional ones. The non-functional ones decide the architecture. A shop for 100 visitors and a shop for a million can do exactly the same things.

## From a day to a second

```text
3,456,000 requests per day / 86,400 seconds = 40 per second
40 x 50                                     = 2,000 per second
20,000 orders per day x 50 / 86,400         = 11.6 orders per second
```

Remember one number: **a day has about 100,000 seconds.** One million per day is about 12 per second. With it you can calculate in your head while others are still opening the calculator.

Then the average is not the peak. People do not come evenly. For the busiest minute plan **three times** the average of the orders: about 35 per second.

## How many are inside?

A shop where 10 people come in each minute and each stays 6 minutes has 60 people inside. This is **Little's law**, and it is true for servers as well:

```text
2,000 per second x 0.06 seconds = 120 requests in the system at any moment
```

If your database gets slow and an answer takes 0.6 seconds, then 1,200 are inside, with the same traffic. This is why a slow system falls over so suddenly. Slow means full.

## How many servers?

In Module 3 you measured: one copy of the backend survives 130 requests per second. You use only 60 percent of it. A server at its limit has no room for the next surprise.

```text
python -m scale estimate
```

```text
Backend copies    (one copy survived 130 requests per second, and we use 60% of that)
  no cache              26
  with a cache           2       (the cache answers 95% of the reads, 138 per second stay)
```

Look at these two lines for a moment. 26 or 2. That is the most important result of the whole envelope, and we have not drawn a single box. 98 percent of the traffic only **reads**. So the question is not "How do we get 26 servers?" but "Why do we answer the same question a thousand times?"

## And the size?

```text
orders     10.9 GB per year
network    64 Mbit per second at the peak
```

Eleven gigabytes. That fits on the USB stick in your drawer. So storage is no reason for a second database. Write that down, somebody will claim the opposite.

## A number needs a parent

On your envelope, each number gets a small note: measured, told by whom, or guessed. "50 times" comes from marketing. Ask how they know. Last year they said 20, and it was 11.

Then ask what happens if they are wrong **upwards**. At 100 times, your design should get slow and say "please wait". It must not lose orders. You decide that now, not in the night.

## Try it

A cinema chain sells tickets for 80 halls with 200 seats, 5 shows each day. For a big film, half of all tickets of a day are sold in the first ten minutes. How many tickets per second is this? (If you get about 67, you are right.)

## What goes wrong

- **Boxes first.** Then you look for a reason for each of them.
- **Four digits after the point.** The envelope answers "10 or 1,000?", not "10 or 11?".
- **Only the average.** The average day never brought a shop down.

## Remember

- Calculate first, then draw. A day has about 100,000 seconds.
- Slow means full: requests per second times duration.
- Reading and writing are two problems. Count them separately.

## Check yourself

**1. 6 million requests per day. How many per second, on average?**

<details>
<summary>Answer</summary>

About 60 to 70. (6,000,000 / 86,400 = 69.)

</details>

**2. Your server gets 100 requests per second, and each takes 0.2 seconds. How many are in work at the same time?**

<details>
<summary>Answer</summary>

20. If the time grows to 2 seconds, it is 200, without one more customer.

</details>

**3. Why do we need 2 copies and not 26?**

<details>
<summary>Answer</summary>

98 percent of the requests read, and a cache answers 95 percent of them. Only about 138 per second reach the backend.

</details>

Next: [Lesson 7.2, Many hands](02-many-hands.md)
