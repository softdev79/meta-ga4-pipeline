# Lesson 12.3: Who takes over?

*Reading: 11 minutes. You need: lesson 12.2.*

Two databases stand there. The first one does not answer. Is it dead? Or is only the line between you and it dead?

From where you stand, **you cannot know**. Both look the same: silence. Everything difficult about this topic comes from this one sentence.

## 1.8 seconds

This is our drill (`replica.py drill`):

```text
  0.0 s  the place where db-a stands has no power, and its line is dead
  1.5 s  the guard has asked 3 times without an answer: db-b, take over!
  1.6 s  the first order on db-b

Nobody could order for 1.8 seconds.
```

Nearly the whole time was *waiting on purpose*. The guard asks every half second, and moves only after three misses. Why not after the first one? Because a short hiccup of the network would then cause a takeover, and a takeover for nothing is itself an outage.

Real systems are more careful than our small guard. With RDS Multi-AZ, count on one to two minutes.

![Three misses, then the takeover](../images/takeover.png)

## Who tells the program?

The backend still knows the address of db-a. There are three ways:

- **The name moves.** The program connects to a name, and the name now points to db-b. RDS does it like this. Your program must not remember the old address for ever, and must open its connections again.
- **The program knows both.** PostgreSQL can do that by itself: two addresses, and `target_session_attrs=read-write`, "take the one that accepts orders".
- **Somebody in the middle knows.** A proxy, for example RDS Proxy.

Whatever you choose: in the program there must be a second try. Our backend from Module 3 has one.

## Orders in doubt

A customer has pressed "Order". The database has saved it. At this moment the power goes out, *before* the answer was on its way. The customer sees an error. Does the order exist?

Nobody knows. It is **in doubt**. The app may simply send it again, and only because of a decision from Module 3: it sends *the same key* with it. If the order exists, the answer is the old order. If not, a new one is made. Without this key you would have the choice between lost and double orders.

## Two bosses

Now the worst case. The power comes back. db-a starts, and nobody has told it that it is not the boss any more:

```text
db-a   TAKES ORDERS   2,310 orders
db-b   TAKES ORDERS   3,434 orders

An old program still has only the address of db-a, and saves three orders there:
  only on db-a: 41 orders    only on db-b: 1162 orders    on both: 2,272
This is called split brain. Both are right and both are wrong, and it gets worse every second.
```

It gets worse every second because orders go into both, and no program can later say what is true. Protection against this:

- **Fencing**, a hard name for a hard thing: before the new one starts, the old one is cut off. Power off, disk away, network rule. Not "please stop", but "you cannot".
- **A majority.** With three guards, two must agree. The one who is alone knows that it is alone, and keeps still. This is why such systems have three or five members, and never two.

And if it has happened? The order of the steps matters:

1. The old one must stop taking orders. At once.
2. **Save what only the old one knows.** Here 41 orders, in a file. People must look at them: did the customer order again?
3. Only then turn the old one back, and let it follow the new one (`pg_rewind`).

Whoever takes step 3 first has deleted 41 orders and does not even know it.

## Try it

Your guard stands in the same building as db-a. The building loses its line to the world. What does the guard believe, what do the customers see, and where should the guard stand instead?

## What goes wrong

- **Too nervous.** One lost packet, and the boss changes. Then back again. This is called flapping.
- **A person as the guard.** At 3 a.m. it takes 20 minutes until somebody is awake enough.
- **Nobody comes back.** After the takeover you have only *one*. The next failure is the big one. Repair on the same day.

## Remember

- Silence is not death. Wait for three misses.
- First cut off the old one, then start the new one.
- Save what only the old one knows before you repair it.

## Check yourself

**1. Why do such systems have three members and not two?**

<details>
<summary>Answer</summary>

With two, each one can only say "the other one is silent". With three there is a majority: whoever sees two is right, whoever is alone keeps still.

</details>

**2. The customer got an error, and pressed "Order" again. Why is there only one order?**

<details>
<summary>Answer</summary>

Both times the app sent the same key. The backend finds the order with this key and gives it back.

</details>

**3. After a takeover, everything works again. Are you finished?**

<details>
<summary>Answer</summary>

No. You have only one database now, and the old one must come back as the follower. And look for orders that only the old one knows.

</details>

Next: [Lesson 12.4, A copy is not a backup](04-a-copy-is-not-a-backup.md)
