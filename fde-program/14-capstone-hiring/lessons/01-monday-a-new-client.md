# Lesson 14.1: Monday, a new client

*Reading: 8 minutes. You need: everything. And a free week.*

Meridian is over. Priya has shaken your hand, Harish has said "not bad", which is a lot for Harish. On Monday at nine there is a mail:

> *Our phones do not stop ringing. 1,400 calls a day, and everybody asks: where is my parcel? We want an AI chatbot that answers these questions, day and night. The budget is approved. You have five days, then you show us something. Rohit*

You know nothing about parcels. There is no lesson that tells you what to do next. Good. That is the job.

## What is different this time

For 16 months somebody held the ladder. The steps were numbered, the right answer was in a folder. Now:

| At Meridian | Now |
|---|---|
| A module for each topic | You decide what you need |
| Weeks | Five days |
| Kind mistakes | A demo on Friday, with strangers |
| "Does it work?" | "Does it help?" |
| We knew the solution | Nobody knows it |

The question of this module is a single one: **does it transfer?** Can you do it again, somewhere else, when nobody has prepared the way? That is also what an interviewer wants to know. They do not care about Meridian. They have their own Harish.

## Three clients

Choose one of them. They are in the FDE Lab, with people that you can talk to and with data that is wrong in interesting ways:

| Client | Mail | Good for you if … |
|---|---|---|
| **Kestrel Logistics**, a courier in Nagpur | "We want an AI chatbot for the phones" | you like operations and mobile things |
| **Sahyadri Health**, six hospitals | "We want an AI that predicts who will not come" | you like data, and people who are careful with it |
| **Bluepeak Insurance**, car claims from Chennai | "We want an agent that decides and pays" | you like processes and agents |

![Three doors](../images/clients.png)

Do you notice something? Each mail contains a *solution*. "We want a chatbot." You know since Module 1 what to do with that. A client who names a solution has a problem that he has not named yet. Your first job is to find it. In all three cases, it is not the one in the mail.

And please: do not read the scenario files, and do not run `fdelab teach`. It shows the client's hidden cards. It works only once.

## The same loop, five times faster

Discovery, design, build, deploy, present, records. In Module 3 one round took seven weeks. Now it takes five days. What do you leave out?

Not a step. You make each one *smaller*. Discovery is not left out, it is one day. Records are not left out, they are one page instead of ten. Whoever leaves out discovery has four days more to build the wrong thing.

## You have more than you think

Make a list tonight of what you already have. You are allowed to use all of it. Real engineers do:

- a login with roles, a database, an API with tests (Module 3)
- a dashboard with live updates (Module 4)
- search in documents, with an evaluation (Module 5)
- an agent that asks before it acts (Module 6)
- a gateway that counts the costs (Module 8)
- images, a cluster, a release robot (Modules 10 and 11)
- twelve templates, from the site survey to the runbook

Somebody who begins on Monday with an empty folder is not braver than you. Only later finished.

## The fear

On Monday evening you will think: "I cannot do this. Everybody will see it." Nearly every engineer knows that evening. It does not mean that you are bad. It means that the task is real. Two things help: write down three things that you *know* at that moment, and go to sleep.

## Try it

Read the three mails in full (`python -m fdelab list`, then `play NAME`, and `/brief`). For each of them, write one sentence: "They say ____, but perhaps the problem is ____." Compare it on Friday.

## What goes wrong

- **Choosing for two days.** All three are good. Throw a coin.
- **Building Meridian once more.** They need no orders and no stock. Take the tools, not the house.
- **Working alone.** Take a classmate: they are your red team on Thursday, and you are theirs.

## Remember

- The mail contains a solution. Find the problem.
- Make every step smaller, leave none out.
- Use everything that you have already built.

## Check yourself

**1. The mail says: "The budget is approved, please build the chatbot." Why do you still ask questions?**

<details>
<summary>Answer</summary>

Because you will be measured by the phones, not by the chatbot. If the calls do not get fewer, nobody will remember who ordered it.

</details>

**2. Is it cheating to use the login of Module 3?**

<details>
<summary>Answer</summary>

No. But you must be able to explain each line of it, and you say openly what is old and what is new. Hiding it would be cheating.

</details>

**3. You have only four days this time. What do you cut?**

<details>
<summary>Answer</summary>

The size of what you build. Not the talks, not the test with a real user, and not the rehearsal.

</details>

Next: [Lesson 14.2, Five days](02-five-days.md)
