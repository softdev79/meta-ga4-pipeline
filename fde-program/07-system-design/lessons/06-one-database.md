# Lesson 7.6: One database is not enough. Or is it?

*Reading: 13 minutes. You need: lesson 7.3.*

"We must shard the database," says the person from the agency, with a serious face. You ask why. "Because of the scale."

You look at your envelope. 138 requests per second. 11 GB per year. A normal PostgreSQL on a medium machine does several thousand simple queries per second and holds some terabytes. **We do not need it.** You will need two things today: the knowledge how it works, and the courage to leave it out.

## The ladder

Climb it from the bottom, and only when the step below is really used up:

1. **Look at the queries.** One missing index makes a factor of 100 (Module 1).
2. **Pool the connections.** 2,000 open ones eat the memory.
3. **A cache.** You have it now.
4. **A larger machine.** One click, some minutes. Boring and good.
5. **Read copies.** A copy follows the original and answers questions. It is a moment behind.
6. **Sharding.** The data is split over several databases. Everything becomes more difficult, for ever.

## A copy is a little late

Kavya changes an address and presses *Save*. The page loads again, reads from the copy, and shows the **old** address. She types it a second time.

The copy was 80 milliseconds behind. This is called **eventual consistency**: sometime they are equal. For a chart it does not matter. For "I have just changed this" it does. The usual solution: whoever has just written reads from the original for some seconds.

## Splitting it

A cupboard with four drawers. Which drawer does an order belong to? The column that decides is the **shard key**, and it is the only decision that you cannot take back easily. 30,000 orders of one day:

```text
shard key         work of the busiest database  databases that work today
day of the order                          100%                     1 of 4
warehouse                                  45%                     3 of 4
customer                                   31%                     4 of 4
```

![Which column decides?](../images/shardkey.png)

By day sounds tidy. But **today** all orders go into today's drawer. One database is on fire, and three sleep. By warehouse: Bengaluru ships nearly half of everything, and the fourth drawer stays empty. By customer: fairly even, and the most frequent question, "Show me *my* orders", opens only one drawer.

The price: "All orders above 10,000 rupees" must now ask **all** drawers and merge the answers. A transaction over two drawers? Hardly possible. This is why it is the last step.

## Adding a drawer

The simplest rule is `hash % 4`: take the remainder. Now you buy a fifth database, and it becomes `% 5`. What happens?

```text
method                       keys that move  fullest server, 1.0 = fair
hash % servers                          80%                        1.02
ring, 100 places per server             19%                        1.16
ring, 500 places per server             20%                        1.05
```

80 percent of all data must move, while the shop is open. The best possible answer is 20 percent, because the new one should have a fifth.

**Consistent hashing** gets there. Think of a clock face. Each server gets many places on it, and each key goes to the next server clockwise. A new server takes over only the pieces directly before its own places. All the others stay where they are. With few places it is unfair (2.37 times too much), with some hundred it is good.

## Buckets: how you would really do it

Even simpler: make **64 small buckets** and put them into 4 databases. A customer always belongs to the same bucket. If you get more databases, you move whole buckets:

```text
Now 4 more databases, while the shop is open:
  moved 32 of 64 buckets, copied 9,843 orders, and 221 new orders came in meanwhile
  PASS  every order can still be found
  PASS  no order exists twice
```

The trick during the move: for a short time new orders go into **both** places, the old ones are copied, and then we switch over. In lab 7.3 you can watch it.

And how do you find order 413284878155661321? In our numbers, the bucket is written inside: time, bucket, counter. Look at the number and you know the drawer.

> [!WARNING]
> This number is too large for JavaScript. Try it in the browser console: type `413284878155661321` and press Enter. The last digits change! So an API sends such numbers as **text**. This mistake has cost many teams a weekend.

## The hot product

One console, 3,000 pieces, 40,000 people. All want to change **the same row**. No sharding helps, because one row lies in one drawer. Here only the queue of lesson 7.4 helps: one worker, one after the other. Or you split the row: ten rows with 300 pieces each. Look for your hottest row first, before you plan.

## Try it

You store messages of a chat app. Which shard key? Which questions become easy, which become difficult? There is more than one good answer, but there are some bad ones.

## What goes wrong

- **Sharding because it sounds good.** Then a team of four works for a year on something that a cache does.
- **A key that grows with the time.** The newest drawer burns.
- **As many buckets as databases.** Then you can never move half of a bucket.

## Remember

- Climb the ladder from the bottom. Sharding is the last step.
- The shard key follows the most frequent question, and never the date.
- Many buckets, few databases.

## Check yourself

**1. Why is the date a bad shard key for orders?**

<details>
<summary>Answer</summary>

All new orders go into the same database. One works, the others wait.

</details>

**2. `hash % 4` becomes `hash % 5`. What is the problem?**

<details>
<summary>Answer</summary>

About 80 percent of the keys get another place and must move. With a ring or with buckets it is about 20 percent.

</details>

**3. An API sends the order number 413284878155661321 as a number. What happens in the browser?**

<details>
<summary>Answer</summary>

JavaScript rounds it, and the last digits are wrong. Send it as text.

</details>

Next: [Lesson 7.7, What may be wrong for a moment?](07-what-may-be-wrong.md)
