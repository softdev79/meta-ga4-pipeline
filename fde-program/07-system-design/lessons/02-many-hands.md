# Lesson 7.2: Many hands

*Reading: 10 minutes. You need: lesson 7.1.*

In the packing hall of Bhiwandi there are ten tables. On Friday Arjun gives parcels to them in turn: table one, table two, table three ... Fair, he thinks.

At table four sits a new colleague. Everything there takes four times as long. By eleven o'clock the other nine are standing around, and at table four there is a mountain that reaches the lamp.

## One machine, larger or more?

You have two ways to grow:

- **A larger machine** (scaling up). Simple, nothing in the code changes. But there is a largest one, it costs more than twice as much for twice the power, and when it breaks, everything is gone.
- **More machines** (scaling out). No limit, and one may break. But now somebody has to distribute the work, and the machines must not have a memory of their own.

The last point is the hard one. If Kavya's shopping basket lives in the memory of server 1, then server 2 says: "Which basket?" So a server that can be copied must be **stateless**: everything that must last is in the database or in Redis. In Module 3 you built it like this from the start. Now you see why.

## Who gets the next one?

The box that distributes is called a **load balancer**. How should it choose? We simulated ten servers, one of which is four times slower than the others:

```text
strategy     half of all below  99% below  sent to the slow server
round robin              48 ms  77,137 ms                    10.0%
random                   49 ms  77,177 ms                     9.9%
least busy               46 ms     216 ms                     3.2%
two choices              46 ms     225 ms                     3.5%
```

![One slow server decides](../images/balancer.png)

**Round robin** gives in turn, as Arjun does. Half of the customers notice nothing. But one in a hundred waits **77 seconds**. The slow server gets as much as the others, cannot finish it, and its line grows and grows.

**Least busy** looks at who has the shortest line. The slow one gets less, just as much as it can do. The difference is not 10 percent, it is a factor of 350.

You say: "But all our servers are equal!" Today. Tomorrow one has a neighbour that is loud, a disk that is dying, or a new version that started a minute ago. **The slow server is the normal case.**

**Two choices** is a beautiful trick: take two at random, and pick the one that is less busy. Almost as good, and nobody has to know the state of all of them. Large systems do it this way.

## Is anybody there?

A load balancer asks every server every few seconds: "Are you well?" This is the **health check**. If it does not answer three times, it gets no more work.

What should the check look at? Not much. If it also asks the database, and the database hiccups for a moment, then **all** servers are "ill" at once, and the balancer switches off your whole shop. This has happened to large companies. In Module 10 you build two different questions for that.

And before a server is stopped for a new version, it must first say goodbye: no new work, finish the old one, then go.

## Where does it stand?

- **DNS**: the phone book gives different addresses. Coarse, and it remembers old answers for minutes.
- **CDN**, such as CloudFront: near the customer. Pictures and pages come from there and never reach you.
- **Load balancer**, such as nginx or an AWS ALB: in front of your servers.

Every layer takes something away before it reaches the next one. That is the whole secret of large websites: **the best request is the one that never arrives.**

## And who balances the balancer?

If you have only one, it is the point where everything breaks: a **single point of failure**. So there are two, or a service that is built of many, like the one from AWS. Go through your drawing with a finger: "What if this box is gone?" Do it for every box. It takes three minutes and is the cheapest reliability test in the world.

## Try it

```bash
python -m scale balancer
```

Then look at the second table: ten equal servers. Now all strategies are equal. Write one sentence for Harish: why does he still not want round robin?

## What goes wrong

- **State in the server.** "It only happens to some customers, and only sometimes."
- **More servers, same database.** Then 20 servers wait for one. You have moved the line, not removed it.
- **Three servers for the load that needs three.** If one breaks, two are too few. Plan N + 1.

## Remember

- Servers without a memory can be copied and thrown away.
- Give work to the one that is less busy. The slow server is the normal case.
- Point at each box: what if it is gone?

## Check yourself

**1. Half of all requests need 48 ms, and still customers complain. How is this possible?**

<details>
<summary>Answer</summary>

Look at the slowest one percent. With round robin and one slow server they wait more than a minute. The middle hides this.

</details>

**2. Why should a health check not ask the database?**

<details>
<summary>Answer</summary>

A short problem of the database would make all servers "ill" at the same time, and a small trouble becomes a total failure.

</details>

**3. What must be true before you can put a second copy of a program next to the first?**

<details>
<summary>Answer</summary>

It keeps nothing in its own memory or on its own disk that a later request needs.

</details>

Next: [Lesson 7.3, Remember the answer](03-remember-the-answer.md)
