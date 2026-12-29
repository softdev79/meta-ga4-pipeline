# Lesson 13.9: The signature

*Reading: 9 minutes. You need: all lessons of this module.*

Three weeks later. Meera has your threat model, the repaired portal, the audit of the account and the report. The green pen is on the table. She reads, slowly, and then she asks: "And where is the backup of the notes of the agent?"

A sign-off is not an exam that you pass with 100%. It is a talk between two adults about the question: *do we know what we are doing, and what we are not doing?*

## Evidence, not adjectives

Compare two answers in a list for a go-live:

| Question | Answer A | Answer B |
|---|---|---|
| Backups? | Yes | Restored on 15 October in 41 minutes, log in `drills/` |
| Rights are small? | Yes | `aws_audit.py`: 0 high, on 3 December, output attached |
| Known holes? | Checked | Scan every night, today 0 critical, 9 accepted with an end date |
| Alarms? | Exist | Game day, 4 November: the phone rang after 4 minutes |

Answer A is a feeling. Answer B can be *checked*, by somebody who does not know you. Each line of a good list has three parts: the claim, the proof, and the date.

You have collected proofs for 16 months: test runs, drills, measurements, design documents. Now it pays off that the FDE loop ends with *Records*. The [readiness review](../templates/readiness-review.md) has 24 lines, and for each of them you already have something from an earlier module.

![Where the evidence comes from](../images/evidence.png)

## The list of what we do not do

The most convincing page is the one that beginners leave out:

- "Between CloudFront and the server the data is not encrypted. We accept this until 30 June, then the load balancer comes. Owner: Harish."
- "One region. If it is gone, we need about three hours (estimated)."
- "We have no person who watches at night. The phone rings for two people."

Each accepted risk has an owner **at the client**. Not you. You will leave one day. And a risk may only be accepted by somebody who can pay for the damage. That is Daniel or Priya, not the engineer who is tired.

## The 80 questions

Big clients send a questionnaire before they buy: "Do you encrypt data at rest? Do you have an incident process? Describe your …" Sometimes 30 questions, sometimes 300. They come on a Thursday and are due on Monday.

Four rules:

1. **Never lie.** The questionnaire becomes part of the contract. A "yes" that is not true is a gift to the lawyers of the other side.
2. **"No" with a plan is a good answer.** "Not yet. Planned for March, until then we do X."
3. **"Does not apply", with a reason.** "We store no card numbers. The payment partner does."
4. **Keep the answers.** The second questionnaire takes two hours instead of two days.

There is a [sheet with twelve frequent questions](../templates/security-questionnaire.md) and [model answers for Meridian](../templates/examples/security-questionnaire-meridian.md). Read them for their tone. They are short, exact and calm.

You will hear names here: **ISO 27001** and **SOC 2** are certificates that an outside company gives after checking your *processes*. **PCI DSS** is for card data. You will not get one of them as an FDE. But your evidence is what the client needs for theirs, so ask early which one matters.

## You and Meera

Many engineers see security as the department of "no". It comes at the end, finds 30 things, and stops the party.

It helps to see it from her side. If something happens, *she* is on the phone at six in the morning, and nobody will remember who wrote the code. She does not want to stop you. She wants to sleep.

So go to her in the **first** week, with a drawing and the question: "What would worry you here?" It costs an hour. The same question in the last week costs a month. Bring her the bad news before she finds it. After the second time, she trusts your good news, too.

And today? You answer her question: "The notes of the agent have a copy in S3 every hour. We tried it on 12 October, and lost 40 minutes of notes. It is on page 3." She turns to page 3. She takes the green pen.

## Try it

Take five lines of the readiness review and fill them in for one of *your* projects. Where do you write "yes" although you have no proof?

## What goes wrong

- **The list is filled in the night before.** You see it at once: all answers are "yes".
- **Accepted by "the team".** A team cannot be called at night. A name can.
- **Signed and forgotten.** Put the date of the next look on page 1. A new drawing, a new review.

## Remember

- Claim, proof, date.
- "No" with a plan is worth more than a weak "yes".
- Meet the security person in the first week.

## Check yourself

**1. The questionnaire asks: "Do you test your backups regularly?" You did it once, in October.**

<details>
<summary>Answer</summary>

"Last tested on 15 October 2027, 41 minutes. Planned every three months." That is true, exact and good. "Yes, regularly" is neither.

</details>

**2. Who accepts the risk "no encryption between CloudFront and the server"?**

<details>
<summary>Answer</summary>

Daniel, after Meera has given her opinion, in writing, with a date when it ends. You explain and recommend. You do not decide for the client.

</details>

**3. Two days before the go-live you find a hole that you built yourself. Only you know it.**

<details>
<summary>Answer</summary>

Tell Meera today, with what it means and your proposal: repair until tomorrow, or go live without this function. If it is found later, the question will not be about the hole, but about you.

</details>

You have finished the lessons. Go on with the [labs](../labs/) and then the [project](../project/README.md).
