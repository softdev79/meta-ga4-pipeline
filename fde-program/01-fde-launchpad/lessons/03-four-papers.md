# Lesson 1.3: Four papers of one page

*Reading: 12 minutes. You need: lesson 1.2.*

It is Friday of week six. You show your work. Priya looks at it for a while and says: "Nice. And where is the stock of the shops?"

"The stock was not part of it."

"But you said it would come!"

Did you? Perhaps you said "good idea" in a meeting. Now you can have a fight about words from five weeks ago. Or you can open one page that both of you signed, and point at a line: *Not included in this phase: stock of the 42 shops.*

Engineers often think that papers are for managers. FDEs learn that papers are for themselves.

![Four papers, one page each](../images/four-papers.png)

## 1. Site survey: what is here?

You know it from the last lesson. People, systems, data, access, quiet hours, rules, dates. You write it for yourself and your team. It takes half a day and it saves the second engineer a week.

## 2. PRD-lite: which problem do we solve?

PRD means *product requirements document*. In big companies it has thirty pages. Yours has one, so it is called "lite". A sponsor reads it in three minutes and says yes or no.

- **Problem.** The sentence from lesson 1.2.
- **For whom.** One real person with a name.
- **How we measure it.** A number today, a number we want, a date.
- **In this phase / not in this phase.** Two lists. The second one is more important.
- **Risks and open questions.** What we do not know yet, and who will find out.

The number is the hard part. Compare:

| Rubber words | Words that hold |
|---|---|
| Orders are processed faster | An order that is paid before 11:00 leaves the warehouse on the same day, 95 of 100 times |
| The page is fast | 95 of 100 visits see the list in less than one second |
| Better data quality | Every broken order is on Arjun's list before 7:00, with the reason |

If you cannot measure it, you cannot be finished.

## 3. SOW: who does what until when?

SOW means *statement of work*. It is the contract in simple words, and both sides sign it. You need five things in it:

- **What we deliver**, as things that one can see or open
- **What we need from you**, with a name and a day: "Harish creates the login until Wednesday"
- **What is not included**
- **When it is accepted**: who looks at it, how long do they have, what must work
- **What happens with changes**: how a new wish becomes a decision

The second point is forgotten most often. Half of all delays come from the customer's side: a login that nobody creates, a person on holiday. When it stands in the SOW, nobody has to be blamed. You only move the line.

## 4. ADR: why did we decide it this way?

ADR means *architecture decision record*. In a year somebody will look at your work and ask: "Why did they not simply open the firewall?" You are gone. The page answers.

An ADR has four parts and never more than one page:

```text
ADR-001: The data leaves the network, nobody comes in          Status: accepted, 20 November 2026

Context        The old database is behind a firewall. Its owner allows no door from the internet.
Decision       A small program inside the network reads five views and sends the new rows out, encrypted.
Other ways     Open the firewall for one address (refused). VPN for us (possible, but gives us the whole network).
               Copy the whole database every night (at two o'clock it makes its backup).
Consequences   Good: no open port, and the owner can switch us off alone.
               Bad: somebody must run and update a small program in the server room.
```

Write the bad consequences too. An ADR without a disadvantage is advertising.

One decision, one file, with a number. You never change an old one. When you decide again, you write a new one, and on the old one you note "replaced by ADR-007".

## When the wish grows

Priya will ask for more. That is good: people only ask for more from work that they like. Do not say yes and do not say no. Say what it costs:

> "We can do the shops. It takes about two weeks. Then the late orders of Gurugram come after the sale. Which one is more important to you?"

You gave her a decision, and she is the right person for it. Write the answer down on the same day in a short mail: "As discussed, ...". That mail is worth more than any meeting.

## Try it

Copy the four templates from [templates/](../templates/) and fill them for Meridian. Use what you found out in the FDE Lab, not what you wish were true. Then compare with the [examples](../templates/examples/). They are not the only right answer. If yours are different and you can explain why, they are good.

## What goes wrong

- **The document is too long.** Nobody reads page four. If it does not fit on one page, you have not understood it yet.
- **There is no "not included".** Then everything is included.
- **The papers are written at the end.** Then they are history. In week one they are a tool.

## Remember

- Site survey: what is here. PRD-lite: which problem. SOW: who does what. ADR: why like this.
- One page each. Numbers instead of rubber words.
- A new wish is a decision about time. Give it to the person who can decide.

## Check yourself

**1. Which line belongs into a PRD, and which into an ADR? (a) "95 of 100 orders leave on the same day." (b) "We use a queue instead of calling the warehouse directly."**

<details>
<summary>Answer</summary>

(a) is a goal that you can measure: PRD. (b) is a technical decision with a reason and with disadvantages: ADR.

</details>

**2. The customer has not created your login, and you lost four days. What helps you now?**

<details>
<summary>Answer</summary>

The SOW with the line "What we need from you", a name and a day. You do not have to blame anybody. You show the line and agree on a new date.

</details>

**3. Why do you write down the disadvantages of your own decision?**

<details>
<summary>Answer</summary>

Because the next engineer must know what you accepted on purpose. Otherwise they "repair" it, or they believe that you did not see it.

</details>

Next: [Lesson 1.4, Ask one table](04-ask-one-table.md)
