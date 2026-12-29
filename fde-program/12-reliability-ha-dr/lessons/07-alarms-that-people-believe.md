# Lesson 12.7: Alarms that people believe

*Reading: 10 minutes. You need: lessons 8.9 and 12.1.*

There is a folder in Harish's mailbox called "Monitoring". A rule puts all alarm mails there. It has 11,204 unread messages.

You ask him when he last looked inside. He laughs. It is the laugh of somebody who has been woken up too often for nothing.

**This company has no alarms.** It has only mails.

## Four rules, one month

We made 30 days of traffic, with the usual small hiccups and three real troubles:

- **A:** payments broken for 25 minutes, at night
- **B:** after a release, 1.2% errors, for nine hours
- **C:** everything away for eight minutes

Then we let four alarm rules loose on it (`python -m sums alarms`):

```text
rule                                 calls  for nothing             A              B            C
any minute above 1% errors              44           37   after 1 min       not seen  after 1 min
above 1% for ten minutes                 2            0  after 10 min   after 10 min     not seen
average of a day above the promise       3            0   after 3 min  after 104 min  after 2 min
burn rate: fast (1 h) or slow (6 h)      3            0   after 2 min  after 177 min  after 1 min
```

The first rule is the one that everybody writes on the first day. 44 calls in a month, 37 of them for nothing. And the long trouble B was lost among them: 49 minutes earlier the phone had rung for a small hiccup, so it kept quiet for an hour. After that, the errors never went away, and so nothing "new" happened.

The second rule is quiet, but it slept through a complete standstill of eight minutes.

## How fast does the money go?

The last rule asks a better question. Not "is there an error?" There is always one. But: **"If it goes on like this, how soon is our budget empty?"**

| What happens | Burn rate | Budget for the month is empty after |
|---|---|---|
| Everything dead | 1000 times | 43 minutes |
| Every 10th request fails | 100 times | 7 hours |
| Every 100th | 10 times | 3 days |
| One in a thousand | 1 time | 30 days: exactly as planned |

![How fast does the budget burn?](../images/burn.png)

Fast fire: wake somebody up. Slow fire: a ticket for tomorrow morning. One in a thousand: nobody needs to know.

(The daily average looks as good as the burn rate in this table. The difference comes afterwards: after a big trouble the daily average stays bad for hours, although everything has been repaired. The burn rate goes quiet.)

## Three questions for each alarm

Before you make a new alarm, answer these. If one answer is missing, do not make it.

1. **Does a customer notice it?** "Processor at 90%" hurts nobody. "Orders fail" does. Watch the pain, not the causes. (Exception: things that will *certainly* hurt soon, like a disk that will be full tomorrow, or a certificate that ends in ten days.)
2. **Must somebody do something now?** If it can wait until morning, it is a ticket.
3. **What exactly?** The link to the runbook belongs in the alarm.

## The runbook

One page, for a person who was asleep two minutes ago:

```text
ORDERS FAIL                                       last tried: 3 November
1. Is it really so?       open /orders. Error or empty?
2. Was there a release?   ./release.sh --list    → less than an hour ago? go back
3. Is the database there? RDS → Events
4. After 15 minutes without an idea: call Harish, 98x xxx. Day and night.
Not allowed: delete anything. Restart the database without a second person.
```

Short sentences, real commands, one phone number, and a date on which somebody tried it. The best line is number 4: it gives permission to call for help.

## Who is on duty?

An alarm needs a person, and a person needs sleep. A few rules that good teams have:

- At least four to six people take turns, a week each.
- Whoever was up at night comes later in the morning.
- More than two calls per night on average? Then new features stop until it is quiet.
- **Each call for nothing is a bug.** It gets repaired like one, on the same day.

And as the engineer who goes to the client: who gets the phone call when you have left? If the answer is "nobody", you are not finished.

## Try it

Look at the four alarms from lesson 11.8. Ask each one the three questions. Which one would you change?

## What goes wrong

- **Alarms from the house that burns.** If the monitoring runs on the server that it watches, it dies silently with it. Ask from outside, too.
- **Everything is green, and customers complain.** You are measuring the wrong thing. Be glad about the complaint, and add a visit like a customer's.
- **The alarm that was never tried.** Switch something off, and see whether the phone rings.

## Remember

- An alarm that calls for nothing teaches people to ignore all alarms.
- Ask how fast the budget is burning.
- Each alarm: a customer feels it, somebody must act now, and here is what to do.

## Check yourself

**1. "Processor above 80%" has called 20 times this month. Nothing was ever wrong. What do you do?**

<details>
<summary>Answer</summary>

Delete it, or make a chart of it. No customer felt it, and nobody had to do anything.

</details>

**2. 1.2% errors since the release of this morning. Do you wake somebody up?**

<details>
<summary>Answer</summary>

It burns the budget twelve times too fast: empty in two and a half days. No reason to wake anybody, but it must be repaired today. In the daytime: go back to the last release.

</details>

**3. What is the most important line of a runbook?**

<details>
<summary>Answer</summary>

Whom to call, and when, so that nobody struggles alone for two hours out of pride.

</details>

Next: [Lesson 12.8, Break it yourself](08-break-it-yourself.md)
