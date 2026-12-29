# Lesson 7.8: The dress rehearsal

*Reading: 11 minutes. You need: lessons 7.1 to 7.5.*

The drawing is beautiful. All boxes have names, all arrows have a direction. Harish looks at it for a long time and asks one question:

"Has anybody seen this work?"

## Small, but real

You do not have 2,000 visitors per second, and no 26 servers. But you have a laptop. So you rehearse at **one tenth**: 200 per second against one copy of the backend that can do 133. The relation is the same: more comes than it can take.

```bash
python -m rehearsal.run
```

```text
step                                 pages delivered  half below  99% below  backend calls  orders accepted  saved
1 as it is today                                 54%    1,028 ms   1,972 ms            196         18 of 32     29
2 + a limit for the waiting line                 69%      384 ms     416 ms            136         32 of 32     32
3 + a cache (5 s)                               100%        2 ms     151 ms             84         32 of 32     32
4 + single flight and stale answers             100%        1 ms     106 ms             82         32 of 32     32
5 + a queue for orders                          100%        1 ms     107 ms             82         32 of 32     32
6 step 1, backend down for 3 s                   55%      494 ms   1,338 ms            196         19 of 32     19
7 step 5, backend down for 3 s                   82%        1 ms     111 ms            100         32 of 32     32
```

![Pages delivered in each step](../images/rehearsal.png)

One step at a time, so you know which one helped. If you switch on five things at once and it is better, you have learned nothing.

## Read it slowly

**Line 1.** Half of the pages do not come at all. That was expected. But look at the orders: 18 accepted, and **29 saved**. Eleven customers have seen an error, although their order is in the database. What do they do now? They order again. This is the worst number in the table, and no monitoring of servers would have shown it to you.

**Line 2.** Only a limit. Not one server more, and all orders arrive. The cheapest improvement of the whole module.

**Line 3.** The cache. 100 percent, and two milliseconds instead of a second.

**Line 5.** The queue changes nothing here? Compare line 6 and line 7. The backend is **down** for three seconds. Without protection 13 orders are lost. With the queue: none. You do not see the use of some things on a good day.

## What a rehearsal does not show

Be honest, and write it below the table:

- One tenth. Some problems only come at ten tenths: the number of connections, the limits of the account, the bill.
- Everything on one computer. No real network, no distance.
- Our crowd is polite. Real people press the button three times.
- The backend is a stand-in, as fast as the real one was in Module 3.

"We tested at a tenth, on one machine" is a good sentence. "It is tested" is not.

## The real rehearsal

Before a real Black Friday you do it with the real system, in these steps:

1. In a copy of the production environment, with ten times, 25 times, 50 times the load.
2. **Until it breaks.** You want to know the number at which it breaks, and what breaks first. "It survived the test" only says that the test was too small.
3. At four in the morning, in production, announced, with everybody in one room.
4. And you break things: switch off one server, then the cache. That is Module 12.

Tell the others first: your payment partner, AWS if it gets large, and Harish. A load test that nobody knows about looks exactly like an attack. **And never test a system that is not yours.**

## Freeze

Two weeks before the day nothing new is released. No feature, no "tiny change". The last rehearsal is worth something only if what runs afterwards is the same as what was tested.

## Try it

Before you do lab 7.4: write down for each of the seven lines what you expect. Then compare. The lines where you were wrong are the ones where you learn.

## What goes wrong

- **Test data without life.** Everybody asks for product 1, the cache shines. Real people look at 50,000 things. Ours are distributed like in a real shop.
- **The generator is the bottleneck.** You have measured your laptop. Our program warns you when it falls behind.
- **Only the average.** Look at the slowest one percent, and at the orders.

## Remember

- Rehearse small but real, one step after the other.
- Compare what was promised with what was saved.
- Say what the test does not show.

## Check yourself

**1. 18 orders accepted, 29 saved. Why is this dangerous?**

<details>
<summary>Answer</summary>

Eleven customers saw an error for an order that exists. They order again, or call. Only a key for each order prevents double ones.

</details>

**2. The queue brings no improvement in the normal test. Do you leave it out?**

<details>
<summary>Answer</summary>

No. Its use shows when the backend fails: 32 of 32 orders are saved instead of 19.

</details>

**3. "It survived the test." What do you ask?**

<details>
<summary>Answer</summary>

At what load does it break, and what breaks first? And how was the test different from real life?

</details>

Next: [Lesson 7.9, Defend it](09-defend-it.md)
