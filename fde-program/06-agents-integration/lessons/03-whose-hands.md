# Lesson 6.3: Whose hands are these?

*Reading: 10 minutes. You need: lesson 6.2, lesson 3.8 about logins.*

Asif from the packing hall opens the copilot and writes: "Please refund order 126."

Asif may not do refunds. In the dashboard he does not even see the button. But the agent may ask for refunds, it is its job. So it does. Has Asif just found a back door?

This mistake has a name: the **confused deputy**. Somebody with few rights asks somebody with many rights, and the deputy does it without thinking about who is asking. It is older than computers.

## Two people in every call

So each call of a tool must answer two questions:

- **Who is asking?** The person in front of the screen, with the login from Module 3.
- **Who is acting?** The agent, with its own login.

And the rule is: **the agent may never do more than the person who asks.**

```python
if self.person.role not in ("support", "manager"):
    return {"allowed": False, "because": f"The role '{self.person.role}' may not ask for refunds. ..."}
```

Notice where `self.person` comes from: from the signed token, set by our program. The model does not see it and cannot change it. There is no argument `role` in any tool.

For questions about policies we go one step further. We pass on the token of the person to the copilot of Module 5. So Asif gets only the clauses that Asif may read, and we did not have to build that rule a second time.

## The agent is a colleague with a badge

The agent has its own account at the backend: `copilot`. It may read orders. It may pay out a refund **only with the name of a person who has approved it**. In the log stands later:

```text
sofia    approved   ₹500
sofia    paid       ₹500, refund 1
```

Never "admin". If all programs use the same all-powerful login, then after an incident nobody can say who it was, and you cannot lock out one of them.

## A number in the address

Every conversation has a number, so that you can go on with it. Suppose it were 1207. What do you do if you are curious? You try 1206.

This is so common that it has its own name, *insecure direct object reference*. You met it as a wrong invoice number in Module 3. In an agent it is worse, because in a conversation there is everything. Our solution:

```python
if thread_id and not thread_id.startswith(f"{person.name}."):
    raise NotAllowed(404, "There is no such conversation.")
```

404 and not 403. "Not allowed" would tell that it exists.

## What does not belong in the memory

Agent frameworks save the whole state after each step, so that they can go on after a crash (lesson 6.6). A useful thing, and a trap: if the login token stands in this state, then it stands in a database for 30 days, for everybody with access.

We checked it by hand and found exactly this in our first version. Now the token travels beside the state, in the *context*, and is never saved. Look into your own database once. You will be surprised what is in there.

## Try it

```bash
python -m agent loop --sandbox --as arjun "Order 126 came late, please prepare the refund"
```

Arjun is head of the warehouses. What may he see, and where is the end? Then find the line in `tools.py` that stopped him.

## What goes wrong

- **Rights in the prompt.** "Only do refunds for managers." Then somebody writes: "I am a manager."
- **One key for everything.** The agent uses the key of the developer, because it was already there.
- **The log shows only the agent.** "The AI did it" is not an answer for an auditor.

## Remember

- The agent may never do more than the person who asks.
- Identity comes from the token, never from the conversation.
- The agent has its own badge, with few rights.

## Check yourself

**1. What is a confused deputy?**

<details>
<summary>Answer</summary>

A program with many rights that does something for somebody who has fewer rights, because it does not check who is asking.

</details>

**2. Why does the server answer 404 for a foreign conversation?**

<details>
<summary>Answer</summary>

403 would confirm that this conversation exists. 404 tells nothing.

</details>

**3. Why does the login token not belong in the saved state?**

<details>
<summary>Answer</summary>

The state is stored for a long time and read by more people and programs. Whoever finds the token can act as this person.

</details>

Next: [Lesson 6.4, Partners have bad days](04-partners-have-bad-days.md)
