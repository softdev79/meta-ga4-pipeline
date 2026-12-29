# Lab 14.4: One hour as an enemy

| | |
|---|---|
| **Time** | 3 hours: practice, one hour attacking, one hour being attacked |
| **Cost** | 0 |
| **AWS services** | what already runs |
| **You need** | A classmate, lesson 14.4, Python |
| **You learn** | To find holes in the work of others, and to say it so that they thank you |

This is the Thursday morning of your capstone.

## Step 1: Practise on the broken portal

In one terminal the portal of Module 13:

```bash
cd fde-program/13-security-incident-response/project/leaky-portal
python run.py
```

In another one:

```bash
cd fde-program/14-capstone-hiring/project
python redteam/redteam.py http://127.0.0.1:8600 --login /login --fields name,password --user asha:sunrise123 --api /invoices
```

```text
Logged in as asha
-- What the browser is told about the page
   MEDIUM  The page does not send the header content-security-policy   [a stolen script could load anything]
...
-- The API, without logging in, and with a forged ticket
   HIGH    GET /debug/config answers without a login
-- How often may somebody try a password?
   HIGH    Passwords can be guessed without a limit   [12 tries, answers: 401, 401, 401, ...]

9 findings, 33 points for the attackers, 38 requests. The report: runs/redteam.md
```

It needs no permission here because it is your own computer. Now the important part: this portal has *ten* holes, and you know them. Which ones did the tool **not** find? You know from lab 13.2 that Asha can read Ravi's invoice. The tool says nothing about it. This is why you are needed.

## Step 2: The paper

Fill in the [permission](../templates/red-team-permission.md) in both directions, and sign it. Then agree on a version and do not change it for an hour.

```bash
python redteam/redteam.py https://THEIR-ADDRESS --login /api/login --user tester:...
```

```text
This is not your own computer. Ask the owner in writing first, then add  --permission "NAME, DATE, UNTIL WHEN"
```

## Step 3: Ten minutes with the tool

With `--permission`. If their system has a chat: `--chat /api/chat:message` sends it some naughty sentences.

## Step 4: Thirty minutes with the head

Be five people, six minutes each: the curious, the greedy, the confused, the talker, the one who left (lesson 14.4). Write down every "oh!" at once, with the exact way to repeat it.

## Step 5: Twenty minutes: does it help?

Read their half page for the client. Then use the thing as the person for whom it was made. Would you use it tomorrow?

## Step 6: The report

The tool has begun it (`runs/redteam.md`). Add your own findings under *Found by thinking*: what, how to repeat it, how bad, proposal. And three things that are good. Give it to them **personally**, not as a file in a chat.

## Step 7: The other side

Now you get yours. One rule: only "Thank you. Show me."

Then decide: red ones until 14:00, the rest on the list. At 14:00 the door is closed.

## You are finished when

- [ ] Two signed papers
- [ ] A report with at least three findings that no tool would find
- [ ] Your own red ones are closed, and tried again *by the person who found them*
- [ ] Your list of open points is ready for the presentation

## If something does not work

| What you see | What to do |
|---|---|
| `The login did not work (500)` or `(422)` | The names of the fields: `--fields username,password`. Look into their `/docs` |
| You have no classmate | Ask in a forum for a partner. Or wait two days and attack yourself. Two days help to forget what you meant |
| Something breaks | Stop, call. That is why the number is on the paper |

Next: [Lab 14.5, With a clock](lab-14-5-with-a-clock.md)
