# Lesson 7.5: Say no, and say it early

*Reading: 12 minutes. You need: lesson 7.4.*

A small restaurant with 20 seats. Outside stand 60 hungry people. The owner is friendly and lets everybody in. They sit on the stairs and in the kitchen, the waiters cannot walk any more, and after an hour **nobody** has eaten.

Next door a man stands at the entrance: "Full. Try again in half an hour." There, 20 people are eating.

## More work, fewer results

150 visitors per second come. The server can do 100. Everybody leaves after 5 seconds:

```text
                          visitors who got their page  told at once to try again
a queue without an end                          1,350                          0
at most 200 in the queue                       10,600                      4,400
```

![Useful answers per second](../images/shed.png)

Read this twice. Without a limit the number of happy visitors falls to **zero**, and it stays there. The server works at 100 percent, but only for people who left long ago. Their answers go into an empty room.

With a limit it does its 100 per second, always. A third of the visitors hear at once: "Very busy, please try again in a moment" (503 with `Retry-After`). This is called **load shedding**. Not nice, but everything else is worse.

## Who may come how often?

One client sends 200 requests per second. A programming mistake of a partner, or a person who buys all consoles with a script. So each client gets a budget, a **rate limit**. The rule here: 100 per minute.

```text
method          clever client gets  worst second  calm client gets
fixed window            200 of 200           100        170 of 170
sliding window          100 of 200           100        170 of 170
token bucket             23 of 200            21        170 of 170
```

The **fixed window** counts from full minute to full minute. The clever client sends 100 at 11:59:59 and 100 at 12:00:00. Both were allowed.

The **token bucket** is like a bucket with 20 coins, into which a coin falls every 0.6 seconds. Each request costs one. A short burst is all right, but in the long run nobody gets more than the drip. The calm client does not notice anything. This is what you want, and what most services use.

The answer is `429 Too Many Requests` with the time after which one may come back. In Module 6 you were on the other side of it.

## The storm that you make yourself

The backend is down for ten seconds. It happens. Then it is back. And falls over again. Why?

```text
the clients try again               most calls in one second  clients who gave up
again after 0.2 seconds                                1,200                  818
backoff: 0.4, 0.8, 1.6 ... seconds                       500                    0
```

100 clients come each second. If all of them ask again every 0.2 seconds, 100 become 1,200. The backend gets up from the floor and twelve times the load is standing on it. This is a **retry storm**, and it is entirely home-made.

So: wait longer after each attempt (**backoff**), and add chance (**jitter**). Why chance? 2,000 dashboards lose the line in the same second, and the server can take 200 per second:

```text
the clients try again               calls in total  last page is back after
backoff: 0.4, 0.8, 1.6 ... seconds         101,000                    952 s
backoff with jitter                         10,806                     18 s
```

With backoff but without chance, all of them wait the same time and come back **together**, again and again. 16 minutes instead of 18 seconds. One line of code: `random.uniform(0, wait)`.

## A state that does not heal itself

The restaurant with 60 people inside has a problem even when nobody new comes. It is so full that it cannot get empty. Engineers call this a **metastable failure**: the reason is long gone, and the system stays down, because it is busy with its own chaos.

You get out only by taking away load: switch off retries, close the door for a moment, let people in slowly. It is good to have this switch **before** you need it.

## What do we throw away first?

Not everything is equally important. For the big day we agreed with Priya:

1. Recommendations and "recently viewed": away at once.
2. Search with many filters: only the simple search.
3. Order history: "Please come back tomorrow."
4. Products and prices: old values from the cache.
5. **Paying: never.**

This list needs a signature **before** the day. At 20:00, with everything red, nobody can have this discussion.

## Try it

```bash
python -m scale limiter
python -m scale retries
```

Then open your own code of Module 4: how long does the dashboard wait before it connects again? Is there chance in it?

## What goes wrong

- **No limit in the waiting line**, "so that nobody is turned away". Now everybody is turned away.
- **Retry in every layer.** Three layers, three attempts each: 27 calls out of one.
- **A limit for each IP address only.** A whole office, or a whole mobile network, may share one.

## Remember

- A friendly no at once is better than a yes that never comes.
- Backoff **and** chance. One without the other is not enough.
- Decide before the day what is thrown away first.

## Check yourself

**1. A server is at 100 percent, and nobody gets an answer. How can this be?**

<details>
<summary>Answer</summary>

It works on requests of people who have already left. The line is longer than their patience.

</details>

**2. What does a token bucket allow that a hard limit per second does not?**

<details>
<summary>Answer</summary>

A short burst, as long as there are coins in the bucket. In the long run the same amount.

</details>

**3. Why is backoff without jitter not enough?**

<details>
<summary>Answer</summary>

All clients that failed together wait equally long and come back together. Chance spreads them.

</details>

Next: [Lesson 7.6, One database is not enough. Or is it?](06-one-database.md)
