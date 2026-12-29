# Lesson 13.6: Would we notice?

*Reading: 10 minutes. You need: lesson 12.7 about alarms.*

"Suppose somebody is inside right now," says Meera. "How would we know?"

You think of the four alarms of Module 11. They tell you when customers cannot order. A thief has no interest in that. For a thief, a shop that runs smoothly is perfect.

## Traces

You cannot stop everything. So the second line of defence is to notice it early. For this you need traces, and you need them *before* it happens. A camera that you buy after the break-in shows an empty room.

| Trace | Shows | Where |
|---|---|---|
| **CloudTrail** | each call to AWS: who, what, when, from which address | one trail for *all* regions, into a bucket of its own |
| **Log of the front door** | each visit of the website | CloudFront or nginx |
| **Log of the programs** | logins, refunds, changed rights | ours, as in Module 3 |
| **Flow logs** | who talks to whom in the network | the VPC, for a real client |

The console shows you the last 90 days of CloudTrail for free. That is good for looking around, and not enough: a thief with enough rights works around it, 90 days are over quickly, and Indian rules ask for 180 (lesson 13.8). So create a trail that writes into a bucket. The first copy is free, you pay a few cents for the storage.

One detail that surprises many people: normally CloudTrail does *not* write down who read which file in a bucket. For a bucket with personal data you switch that on ("data events", about 0.10 USD for 100,000 lines). In our drill it was switched on. Without it, we could never say which files were copied, and we would have to assume: all of them.

Then protect the traces. In our drill the thief tries this:

```text
14:07:02  StopLogging   AccessDenied
```

First thieves switch off the camera. Here it did not work, because the stolen user had no right to it. The bucket with the traces belongs into another account, or at least gets a lock against deleting.

## Three alarms that find most thieves

You do not need an expensive product to begin. Remember what thieves *do*:

1. **They spend your money.** A budget with an e-mail. In our drill it is the budget that wakes you, eleven hours after the first call. Not elegant. But without it, you would have noticed at the end of the month.
2. **They give themselves a way back.** `CreateAccessKey`, `CreateUser`, `AttachRolePolicy`. How often does that happen on a normal day? Never. Then each time is worth a message.
3. **They ask at closed doors.** Whoever does not know the house tries every handle. Ten `AccessDenied` in five minutes, from a user who normally has none, is a clear sign.

![A quiet week and a loud evening](../images/denied.png)

This is the most useful idea in detection: do not ask "is this bad?" but "**is this normal?**" The old export user makes three calls per night, at 20:30, from our server. For years. Then one day it makes 42 calls, most of them from 13:31 on, from another country. You need no list of bad addresses to see that.

## Noise

On the same day Arjun writes: "Somebody is knocking at the shop with strange addresses like `wp-login.php`. Are we attacked?"

```text
203.0.113.77 "GET /wp-login.php" 404
203.0.113.77 "GET /.env" 404
203.0.113.77 "GET /phpmyadmin/" 404
```

240 visits within 16 minutes. And it means nothing. This rain falls on every address of the internet, all day. Programs search for old WordPress pages, and we do not have one. The answer is always 404.

Loud and harmless, quiet and dangerous: this is normal. The thief in the drill makes 41 calls altogether, among hundreds of normal ones. If you make an alarm for each 404, nobody will read the one that counts.

So for Arjun: "Good that you asked. This is rain. Tell me if one of these ever gets a 200."

## A trap for the curious

A cheap trick that works surprisingly well: leave out something that *nobody* has a reason to touch. A user called `backup-admin` without any right. An entry in the customer table with an e-mail address that is used nowhere else. The day somebody uses that key, or the day an advertisement arrives at that address, you know: somebody was here. There are no false alarms, because there is no honest reason. This is called a **canary**, after the birds that miners took underground.

AWS also has a service that looks for strange behaviour by itself, **GuardDuty**. Its first 30 days are free, then you pay by the amount of logs. For a client: yes, in all regions. For your lab account: try it, and put a reminder on day 28.

## Try it

Open CloudTrail → Event history in your account, and filter for `ConsoleLogin`. Do you know each line? Then filter for "Error code: AccessDenied".

## What goes wrong

- **Traces that nobody looks at.** Then you have only evidence, not an alarm.
- **Traces with secrets.** Passwords and card numbers do not belong into logs. Otherwise the log is the loot.
- **Only the region where you work.** A trail for one region is blind in Tokyo.

## Remember

- Collect the traces before, and put them where the thief has no right.
- Not "is it bad?" but "is it normal?"
- Money, new keys, closed doors: three alarms that cost nothing.

## Check yourself

**1. Which single alarm would you set up in a new account in the first ten minutes?**

<details>
<summary>Answer</summary>

The budget with an e-mail. It is free, it works in all regions, and it also catches your own forgotten database.

</details>

**2. An address asks for `/.env` 40 times and gets 404. What do you do? And if it had got 200 once?**

<details>
<summary>Answer</summary>

For 404: nothing. For 200: it is an incident. Our file with secrets has been read. Change all secrets in it at once, then close the door, then look what was done with them.

</details>

**3. Why should the bucket with the traces be in another account?**

<details>
<summary>Answer</summary>

Whoever becomes an administrator in the shop's account can delete everything there, also the traces. In the other account they are nobody.

</details>

Next: [Lesson 13.7, The first hour](07-the-first-hour.md)
