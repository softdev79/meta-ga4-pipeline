# Lesson 13.7: The first hour

*Reading: 12 minutes. You need: lesson 13.6, the three hats of lesson 12.9.*

Friday, 17 December 2027, 06:25. Three weeks after Black Friday. Your phone rings: "Meridian monthly: ACTUAL cost has passed 80% of your budget. 51.37 USD." Yesterday it was 21.

At 06:27 Priya writes: "I see an alarm about money. Is that us? I have a call with the board at 10:00."

You are awake. What do you do first?

## An outage and a break-in are different

In Module 12 you learned: first stop the pain, going back is better than understanding. It is still true. But there are three differences.

- **Somebody is on the other side.** They see what you do, and they react.
- **You need the evidence.** For the law, for the customers, and to know what was taken.
- **"It works again" is not the end.** They may have left a second key under the mat.

So the first hour has an order:

![The first hour](../images/first-hour.png)

## 1. Is it real?

Five minutes. Which user, from which address, since when? One user at two places at the same time is the clearest sign:

```bash
jq -r 'select(.userIdentity.userName=="report-export") | .sourceIPAddress' cloudtrail.jsonl | sort | uniq -c
```

Then write to three people: "I believe that somebody is using one of our keys. I am working on it. Next message at 07:00." Say what you know, and say what you do *not* know yet. From now on, write down everything with a time.

## 2. Close the doors

First the keys, because a key reaches everything. Then the servers.

**Switch off, do not delete.** A key that is off can no longer do harm. But you can still see when it was last used. And if you were wrong, you switch it on again. Our tool first says what it *would* do:

```bash
python contain.py user report-export
```

```text
WOULD  switch off the key AKIAI44QH8DHBEXAMPLE of report-export, made on 29 Dec 2026
WOULD  switch off the key AKIAIOSFODNN7EXAMPLE of report-export, made on 29 Dec 2026
WOULD  forbid report-export everything

Nothing has happened. If this is right, add --really.
```

Look at the third line. With a stolen key one can make short-lived keys which stay valid for hours, *also after the first key is off*. A "deny everything" on the user stops these as well.

Look at the second line, too. Two keys? Harish knows only one.

Before you press Enter, one question: **who else uses this?** The nightly export does. It will fail tonight. That is acceptable, but Harish must hear it from you, and not find it out tomorrow.

## 3. Keep the evidence

There are six strange servers in Tokyo and São Paulo. Everybody wants to press "terminate" now. Then the disk is gone, and with it the answer to "what did they do there?"

Instead: a label "evidence, do not delete", a copy of the disks, and a firewall without a single rule. The server keeps running, in an empty room. Now nobody can talk to it, and its memory is still there for the experts. (Connections that are already open can live on for some minutes.)

Copy the logs to a safe place, too. After the reports are written, and Meera agrees, you delete the servers. They cost money every hour, so do not wait for a week.

## 4. What did they leave behind?

The most frequent mistake: you switch off the key, it gets quiet, everybody goes to breakfast. In the drill, the thief made a **second key** at 14:05. A different address uses it at midnight.

So look for everything that was *made* since the first call: users, keys, roles, policies, functions, servers, in **all** regions:

```bash
jq -r 'select(.sourceIPAddress=="198.51.100.23") | select(.eventName|startswith("Create")) | .eventName + "  " + (.errorCode // "it worked")' cloudtrail.jsonl
```

```text
CreateAccessKey  it worked
CreateUser  AccessDenied
```

## 5. What did they take?

This is the question for the reports, and for Priya. Be exact. Not "customer data", but: "the file `customers-2023-11.csv`, on 16 December at 13:50 UTC". How many people are in it? The file has 1,184 lines. But some people are in it twice, and twelve are test entries. The right number is another one, and you will find it in the lab. If you do not know a number yet, say so. **A number that you have to correct later costs more trust than "we are still counting".**

One comfort: small rights did their work. `ListUsers`: denied. `StopLogging`: denied. The database: denied. With an administrator's key, this would be another story.

## 6. Hand over, breathe

After an hour somebody else must know everything you know. Write five sentences: what happened, what is closed, what is open, who does what, when is the next message. At 09:30 Priya needs three sentences for the board. "A key that an external agency published by mistake was used by strangers for eleven hours. We have closed it. The shop itself was not touched; a list of customers from 2023 was copied, and we are preparing the reports."

And Karan of the agency? He pushed a script to his own GitHub to finish it at home. "All good!" Do not shout at him. If he is afraid, the next one will not tell you. Ask how it was *possible*: why was there a key from 2023 in a script at all?

## Try it

Write a card for your wall: five lines, what you do in the first ten minutes. Whom do you call, and what is their number? Do not look it up in a system that may be broken into.

## What goes wrong

- **Tidying up first.** Deleted servers cannot talk.
- **Talking on the channel they can read.** If the chat may be broken into, use the phone.
- **Switching off everything.** Then you have made the outage yourself. Close what is stolen, not the shop.
- **Restarting the server "to be safe".** The memory is empty, and perhaps so is the disk.

## Remember

- Keys first, then servers, then: what did they leave behind?
- Switch off, do not delete. Label, copy, isolate.
- Exact numbers, or "we do not know yet".

## Check yourself

**1. You have switched off the stolen key. Why can calls still arrive for some hours?**

<details>
<summary>Answer</summary>

Short-lived keys made with it are still valid. And there may be a second long key. "Deny everything" on the user, and a look at `CreateAccessKey`.

</details>

**2. Somebody steals the keys of our server's role. You cannot switch off a role without stopping the shop. What now?**

<details>
<summary>Answer</summary>

Forbid everything to keys that were given out before this minute (`aws:TokenIssueTime`). The real server gets new ones by itself and goes on. But close the hole first, or they fetch new ones too. That is `contain.py role NAME`.

</details>

**3. Priya has a call with the board at 10:00 and asks: "Is it over?"**

<details>
<summary>Answer</summary>

"The doors that we know are closed. We are still looking for others, and I will tell you at 09:45 how far we are." Never "yes" in the first hours.

</details>

Next: [Lesson 13.8, The clocks that run](08-the-clocks-that-run.md)
