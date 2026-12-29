# Lesson 12.6: When a whole region is gone

*Reading: 11 minutes. You need: lessons 12.2 and 12.4.*

20 October 2025. In us-east-1, the oldest region of AWS, two programs that look after an address book got in each other's way. The address of one database service disappeared, and with it many other services that depend on it. For most of a day, banks, games and even some doorbells stood still, all over the world. [The report of AWS](https://aws.amazon.com/message/101925/) is worth reading.

All buildings had power. All disks were fine. **The second copy in another building did not help anybody.**

## Four ways, four prices

| Way | What is ready in the second region? | Back after about | Data lost | Price |
|---|---|---|---|---|
| **Backup and restore** | Only the backups | hours | up to hours | nearly nothing |
| **Pilot light** | The database copy runs, the rest is only a plan | 30 to 60 minutes | seconds | small |
| **Warm standby** | Everything runs, but small | minutes | seconds | about a third more |
| **Active in both** | Everything runs, and works all the time | seconds | see below | double, and more than double the work |

![Four ways, four prices](../images/four-ways.png)

(The times are orders of magnitude. Yours come from a drill.)

After Module 11 you have the first way nearly for free: your house is a text. `terraform apply` in another region builds it again. What is missing is a copy of the backups and of the images over there, and somebody who has tried it.

For most clients the first or second way is right. How often does a region fail? A few times in ten years. What does Meridian lose in half a day? This is not a technical question. It is a line in your table for Daniel.

## Both at once

We have built the fourth way, small and cheap: a function in two regions, and one table that both share (a DynamoDB *global table*). Then we switch off a region in the middle of the sale:

```text
  0.0 s   10 orders per second. The app of our customers knows both addresses
 10.0 s   us-east-1 is switched off
 20.0 s   us-east-1 is repaired

300 orders, 300 accepted, 0 customers saw an error.
198 were taken by us-east-1, 102 by us-west-2. 2 had to be sent more than once.
```

It looks like magic. Now the small print, because it took us three attempts.

## Trap one: news needs a second

An order in us-east-1 is seen in us-west-2 after one second. Now both regions sell the last ten pieces of an article:

```text
us-east-1 sold 10, us-west-2 sold 10. Together 20, and we had 10.
10 customers paid for nothing.
```

Each one looked at its own copy, and each one was right. When both write the same thing, **the last writer wins**, and the other one is forgotten, without an error.

The way out is not technical but a rule: **each thing has one home.** Each region gets its own shelf with five pieces. Or each customer has a home region that writes for them. Then nobody argues.

## Trap two: numbers

"Order number = last number + 1" works with one database. With two, both make number 4711. And in our drill, an order that was sent twice got two numbers, one in each region: 300 orders, but 301 in the books.

So the number is made **from the order itself**: a fingerprint of the customer and the key. Whoever calculates it, in whichever region, gets the same result. An order that arrives twice is then the same order.

## Trap three: CloudFront helps only with looking

CloudFront can have a second server and switches to it by itself. But only for requests that read (GET, HEAD, OPTIONS). It never sends an order again. And that is right: it cannot know whether the first try was already saved. Sending again is the job of the app, with the same key.

## Going back is harder

Switching over is one half. Then the first region is repaired. When do you go back, and what happened in the meantime? Plan the way back too, in daylight, not on the same night.

## Try it

For the *copilot*, which of the four ways would you choose, and with which sentence would you explain it to Sofia?

## What goes wrong

- **The plan needs the broken region.** The console login, your state bucket, the images: all in us-east-1. Copy what you need for building somewhere else.
- **Everybody moves at once.** When a big region fails, thousands of companies start servers in the next one. Those who must *start* something may get nothing. Those who already *run* something are fine.
- **Laws.** May the data of your customers leave India? Mumbai and Hyderabad are two regions in one country. Ask Meera first.

## Remember

- Four ways: from cheap and slow to expensive and fast. Choose for each system.
- In two regions each thing needs one home, or the last writer wins.
- Make numbers from the order, not from a counter.

## Check yourself

**1. Which way have you nearly got after Module 11, and what is missing?**

<details>
<summary>Answer</summary>

Backup and restore. Missing are copies of the backups and images in the second region, and a drill.

</details>

**2. Both regions change the same row in the same second. What happens in a global table?**

<details>
<summary>Answer</summary>

The last writer wins, and the other change disappears without an error. So give each row one home.

</details>

**3. Why is CloudFront's failover not enough for orders?**

<details>
<summary>Answer</summary>

It only repeats reading requests. An order must be repeated by the app, with the same key.

</details>

Next: [Lesson 12.7, Alarms that people believe](07-alarms-that-people-believe.md)
