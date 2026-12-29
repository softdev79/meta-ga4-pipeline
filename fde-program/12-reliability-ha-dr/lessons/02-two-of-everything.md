# Lesson 12.2: Two of everything?

*Reading: 10 minutes. You need: lesson 12.1.*

Harish has drawn the live system on the whiteboard. You give him a red pen. "Cross out one box. Any box. Is the shop still there?"

He crosses out one of the two backends. Still there. He crosses out the server. Silence.

## Looking for the single point

A **single point of failure** is a box without which nothing works. The exercise with the red pen finds most of them. The rest hide:

- the *line* between two boxes
- the login service, the DNS name, the certificate that ends on a Sunday
- a password that only one person knows
- the *same mistake in both copies*: two servers with the same broken release are not two

For Meridian after Module 11: one server, one database (unless you pay for the second copy), one region, and one person who understands Terraform. You.

## The simple case: things without a memory

A backend knows nothing by itself. Everything is in the database. So take two, or ten, and put a front door before them that sends nobody to a dead one. This is what we built in Module 10, and in the game day one of them dies and the customers notice nothing: 51 visits, 0 errors.

**Put the copies in different buildings.** AWS calls them *availability zones*. Two copies on one server protect you from a crash of the program, but not from a power cut.

## The difficult case: things with a memory

A database cannot be doubled so easily. The copy must know everything that the first one knows. A customer orders. When do we say "confirmed"?

- **We do not wait for the copy** (asynchronous): fast. But if the first one dies now, the copy may not know the last orders.
- **We wait until the copy has written it too** (synchronous): nothing is lost. But every order has to travel to the copy and back.

We have measured it, with eight customers who order without a break, and a power cut in the middle:

| Where is the copy? | Do we wait? | Orders per second | One order takes | Confirmed orders that are lost |
|---|---|---|---|---|
| Next building, 1 ms | no | 374 | 1 ms | 0 |
| Next building, 1 ms | **yes** | 315 | 5 ms | **0** |
| Other continent, 100 ms | no | 376 | 1 ms | **40** |
| Other continent, 100 ms | yes | 36 | 204 ms | 0 |

![Waiting or losing](../images/wait-or-lose.png)

Look at the first line, too. "0 lost" was luck there, not a promise. The second line is a promise.

Now you see why the cloud is built as it is. **Inside a region**, the buildings are only one or two milliseconds apart: we wait, and lose nothing. **Between regions** waiting would make the shop ten times slower: we do not wait, and accept that some seconds of orders may be lost. No money in the world changes this. It is the speed of light.

On AWS, "Multi-AZ" of RDS is line two: a copy in another building, and each write waits for it. A "read replica in another region" is line three.

## Is it worth it?

You remember lesson 11.9: the second copy costs 134 dollars a month. One minute without orders in the busiest hour of the year costs about 207. Most months you pay for nothing. That is what insurance is.

## Try it

Take your own drawing of the live system, and the red pen. For each box: what does the *customer* see when it is gone? Use three words only: *nothing*, *less*, *dark*.

## What goes wrong

- **The second one is a different one.** It was set up by hand two years ago, and nobody has updated it since. Build both from the same plan.
- **Both are 70% full.** One dies, and the other one must do 140%. Two servers are only two if one of them can do it alone.
- **The unused spare.** A spare that never works is probably broken. Let it work a little each day.

## Remember

- Take a red pen, cross out one box, ask what the customer sees.
- Inside a region: wait for the copy. Between regions: you cannot.
- Two are only two if they can fail separately.

## Check yourself

**1. We run three backends on one server. Which failures does this protect us from?**

<details>
<summary>Answer</summary>

From a crash of one backend, and from a gap during a release. Not from the death of the server, the building, or the database.

</details>

**2. The copy stands 100 ms away and we do not wait. Why are orders lost although they were "confirmed"?**

<details>
<summary>Answer</summary>

They were still on their way when the power went out. The first database had confirmed them, and nobody else knew them.

</details>

**3. A colleague wants synchronous copies to another continent, "to be safe". What do you say?**

<details>
<summary>Answer</summary>

Each order then takes 200 ms longer, and we manage 36 instead of 376 per second. Ask whether losing a few seconds of orders once in ten years is really worse than a slow shop each day.

</details>

Next: [Lesson 12.3, Who takes over?](03-who-takes-over.md)
