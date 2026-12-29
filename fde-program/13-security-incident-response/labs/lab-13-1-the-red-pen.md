# Lab 13.1: The red pen

| | |
|---|---|
| **Time** | 2 hours |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | Your drawing of Meridian, or `11-aws-terraform/images/architecture.png`. If possible, another person |
| **You learn** | To make a threat model that somebody uses |

## Step 1: The drawing

Copy the [threat model template](../templates/threat-model.md). Put your drawing in. Is everything on it through which somebody can come in?

- the website, the API, the live messages
- the copilot and the agent, and the *texts* that they read
- the partners who call us (payment messages)
- GitHub, which may publish our software
- people: the console, `aws login`, Session Manager
- the old server with the nightly export

## Step 2: The red lines

Draw a red line at each place where trust changes. At Meridian you should find about six. Give the arrows that cross a line a number.

## Step 3: Six questions

For each numbered arrow, ask the six questions of lesson 13.1. Say them aloud. Write down only what is possible: "Somebody could …, because …".

Work with a friend, if you can. One is the thief, the other one the builder. Change after 30 minutes. The thief gets a point for each "hm".

You should reach at least 15 lines. If you are stuck, here are three to begin with:

<details>
<summary>Three examples</summary>

- Payment message, spoofing: somebody could tell us "order 4711 is paid", because the address is public. (What did we do against it in Module 3?)
- Customer e-mail to the agent, elevation: a sentence in the mail could make the agent refund money. (What did we do in Module 6?)
- Release robot, tampering: somebody who can change a file in `.github/` can bring any code onto our server. (Who can?)

</details>

## Step 4: How easy, how bad?

Give each line two numbers from 1 to 3, and multiply. Sort. Then for the five at the top: what is already done against it, and **where is the proof**? Look into the code, not into your memory.

## Step 5: Meera's turn

Give the page to somebody who does not know the system. They may ask for ten minutes. Write down each question that you could not answer. These are the best lines of your model.

## You are finished when

- [ ] The drawing has red lines and numbered arrows
- [ ] At least 15 threats, each with two numbers
- [ ] The top five have a measure, a proof, and a person
- [ ] At least one risk is accepted, with a reason and an end date

## If something does not work

| What happens | What to do |
|---|---|
| "I find nothing" | You are thinking like a builder. Take one arrow and *lie* on it: wrong number, wrong name, twice, too much, too early |
| "I find 60 things" | Good. Only the nines and sixes get a plan, the others one line each |

Next: [Lab 13.2, Break in](lab-13-2-break-in.md)
