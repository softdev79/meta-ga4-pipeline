# Lesson 14.6: When you are gone

*Reading: 7 minutes. You need: lesson 14.5.*

Friday, 17:00. The demo went well. People have clapped, there was tea. Rohit says: "Great! We keep it." And Vivek, who is the whole IT department, looks at you with big eyes: "Who will look after this?"

Most projects do not die on the stage. They die three weeks later, quietly, because nobody knows the password.

## Three endings

Every pilot ends in one of three ways. Decide *with* the client which one it is. Today, not "some time":

- **It goes on.** Then it needs an owner, money and a date.
- **It stops.** Then it is switched off properly, the data is deleted, and what was learned is written down. That is a good result, too. Five days for "we now know that we do not need it" is cheap.
- **It is parked.** That means until a date with a decision. Without a date, parked means dead, and it still costs money.

![Three endings](../images/endings.png)

## The hour of the handover

Sit next to Vivek, and let *him* type. Whoever gets explained something nods. Whoever types asks.

He has to do five things himself, while you are silent:

1. Start it, and see that it runs
2. Change one small thing, and bring it out
3. Go back to the version before
4. Bring back the data
5. Find out what it costs

Each time he stops, a sentence is missing in your README. Write it in immediately. This hour is worth more than ten pages.

## The folder

What stays? One place, not a chat, not your laptop:

```text
README.md        what it is, for whom, how to start it. One page
decisions.md     what we decided, and why. Also what we decided against
runbook.md       three situations, commands to copy
limits.md        what it cannot do, what the red team found and is still open
costs.md         what it costs today, and at ten times the size
access.md        who has which rights. No passwords! And when yours end
```

The second file is the one that is thanked for most. In half a year somebody asks: "Why did they not simply use …?" The answer is there, with a reason. Otherwise they will tear it out and learn the same lesson again.

## Take your key off the ring

The last thing on Friday: **your own access ends.** You ask for it yourself. You delete the data of the client from your computer, and you write that you have done it. For you, too, it is a protection: if something happens in March, it was not you.

In your lab account: `terraform destroy` or `stack.sh down`, then `leftovers.py`. You know this by now.

## Two messages

**To the client, the same evening**, five sentences: what they have now, what was decided, who does what until when, what is still open, and thank you, with names. Lata and Imran did not have to talk to you.

**To your own team**, a week later: what will the next client also need? At a company, FDEs are the ears of the product team. A page like this, with evidence and not as a wish list, can change more in a product than many meetings:

> *Seen at three clients: … What they do instead: … How often: … What I built around it: … Proposal: …*

## And one question to yourself

Take twenty minutes on Saturday. What would you do again? What not? Where did you lose the most time? Write it into the journal. In lesson 14.8 these lines will be gold.

## Try it

Give the README of any earlier project to somebody who does not know it. They may not ask you anything. How far do they get in fifteen minutes?

## What goes wrong

- **"Just call me."** Kind, and wrong. You are the only one who can repair it now, for ever.
- **40 pages.** Nobody reads them. One page that is right.
- **The demo keeps running.** With the client's data, at your expense, until the credit is used up.

## Remember

- Go on, stop or park. With a date.
- Let the other person type.
- Your own access ends, and you ask for it yourself.

## Check yourself

**1. Rohit says: "We will see." Which of the three endings is this?**

<details>
<summary>Answer</summary>

None. Ask: "Shall I switch it off on Friday the 29th, if I do not hear anything?" That gives it a date, and people suddenly decide.

</details>

**2. Vivek says that he understood everything. Are you finished?**

<details>
<summary>Answer</summary>

Not yet. Let him do the five things while you watch. "Understood" and "can do" are different.

</details>

**3. Why do you write down what you decided *against*?**

<details>
<summary>Answer</summary>

Because that is what cannot be seen in the code. Somebody will have the same idea again, and needs the reason, perhaps because it is no longer true.

</details>

Next: [Lesson 14.7, Work that can be seen](07-work-that-can-be-seen.md)
