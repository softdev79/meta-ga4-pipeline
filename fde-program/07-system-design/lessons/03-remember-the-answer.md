# Lesson 7.3: Remember the answer

*Reading: 12 minutes. You need: lesson 7.1.*

"How much is the pressure cooker?" On Black Friday 900 people ask this in one second. The database looks it up 900 times. It gives the same answer 900 times.

If you ask a shop assistant the same thing twice, they remember it. That is a **cache**: a small, fast memory for answers, in front of a slow place.

## How much does it help?

This depends on one number, the **hit rate**: how many questions the cache answers alone. From 90 to 95 percent sounds like little. But the database sees what is **left**: 10 percent before, 5 percent now. Half.

## All or only the favourites?

People do not look at all products equally. A few are visited all the time, most of them hardly ever:

```text
cache size  share of the products  answered by the cache
500                            1%                    48%
5,000                         10%                    72%
25,000                        50%                    89%
```

One percent of the products gives half of all hits. This is true almost everywhere, from films to news. But now look at Meridian's size: 50,000 products, 10 MB. **All of it fits.** So we do not need a clever plan for what to throw away. Always calculate the size first.

## How long is it true?

A cached price can be old. So each entry gets a time to live, **TTL**:

```text
an entry lives  normal day, 40 per second  Black Friday, 2,000 per second
5 seconds                             30%                             64%
30 seconds                            46%                             79%
1 minute                              52%                             85%
5 minutes                             66%                             94%
```

![How long an answer lives](../images/ttl.png)

Two surprises. First: a cache gets **better** when more people come. Exactly when you need it. Second: five minutes is a business question. May a price be five minutes old? Priya says yes for prices, no for "only 3 left". So these are two different entries with two different times.

At the moment of paying, we never ask the cache. There the database decides, with a transaction.

If you cannot wait: when a price changes, delete the entry. This is called **invalidation**, and it is more difficult than it sounds, because somebody will change the price in a third system that does not know about your cache. So keep the TTL as well, as a safety net.

## The stampede

10:00:00. The entry for the most popular product becomes too old. 1,000 people per second want it. The database needs 0.3 seconds for the answer. In these 0.3 seconds 300 people ask, find nothing, and **all** go to the database.

```text
protection              queries in 30 s  most at the same time  visitors who waited
no protection                       897                    316                  897
single flight                         3                      1                  897
stale while revalidate                3                      1                  296
```

Three medicines:

- **Single flight.** The first one goes. All others wait for *that* answer.
- **Stale while revalidate.** The old answer is given out for a moment longer, while one person fetches the new one. Only the very first visitors wait at all.
- **Jitter.** If you fill the cache at 10:00 with 5,000 products and all live 60 seconds, all 5,000 die at 10:01. Give them 48 to 72 seconds, by chance, and the wave becomes a gentle hill.

"Stale" has one more gift: if the backend is **down**, the shop goes on showing the last prices. Customers can browse while you repair.

## Where to remember

| Place | Good for | Careful |
|---|---|---|
| The customer's browser | pictures, scripts | you cannot get it back |
| CDN (CloudFront) | everything that is equal for all | never pages with a name on them |
| Redis or Valkey | prices, stock, sessions | one more thing that can fail |
| Memory of the program | tiny, unchanging things | each copy knows something different |

And if the cache fails? Then the full 2,000 per second hit a database that is built for 138. A cache that you need to survive is no longer a cache. It is a part of the system, and needs a plan of its own: a second copy, and a limit in front of the database.

## Try it

```bash
python -m scale cache
```

Look at the two pictures at the end. In which second would you **not** like to be the database?

## What goes wrong

- **A page with a name in the CDN.** Customer B sees the orders of customer A. This is one of the most frequent data leaks. If in doubt: `Cache-Control: private, no-store`.
- **An empty cache at the start of the sale.** Warm it: ask for the 1,000 most popular products ten minutes before.
- **"Not found" is not cached.** Then somebody asks for products that do not exist, and each time you go to the database.

## Remember

- What counts is what is left over: from 90 to 95 percent halves the work.
- Calculate the size. Small things fit completely.
- Single flight, stale answers and jitter against the stampede.

## Check yourself

**1. The hit rate rises from 98 to 99 percent. What does the database notice?**

<details>
<summary>Answer</summary>

Half as many queries: 1 percent instead of 2.

</details>

**2. What does "single flight" do?**

<details>
<summary>Answer</summary>

When an answer is missing, only one request fetches it. All others wait for this one instead of asking the database as well.

</details>

**3. Why does each entry live a slightly different time?**

<details>
<summary>Answer</summary>

So that they do not all expire in the same second and hit the database as one wave.

</details>

Next: [Lesson 7.4, The waiting line](04-the-waiting-line.md)
