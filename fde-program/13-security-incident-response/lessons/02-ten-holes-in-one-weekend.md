# Lesson 13.2: Ten holes in one weekend

*Reading: 13 minutes. You need: lesson 13.1, HTTP and SQL from the first modules.*

Meridian has a portal for its suppliers. They look at their invoices there and change their phone number. An agency wrote it in one weekend. It works. Nobody has complained.

Meera would like to know if it may stay on the internet. You start it on your own computer, and you play the thief. After ten minutes you have read an invoice of another company, you are a member of the staff, and you hold the AWS keys of the server.

> [!WARNING]
> You do these things only to programs that run on your own computer, or with a **written** permission: who, what, from when until when. Trying it on somebody else's website is a crime, also "only to look", also when you mean well.

## One mistake, ten faces

Look at the login:

```python
sql(f"SELECT * FROM users WHERE name = '{body['name']}' AND password = '...'")
```

And now type this as your name: `neha' --`

```sql
SELECT * FROM users WHERE name = 'neha' --' AND password = '...'
```

The `'` ends the text. The `--` makes a comment out of the rest. The database no longer asks for a password. You are Neha.

The visitor sent *data*, and the program read it as a *command*. This is the most important idea of the lesson. Four of the ten holes are this one mistake in different clothes:

| Hole | The data becomes … | The repair |
|---|---|---|
| 1. SQL injection | a command for the database | hand over values separately: `WHERE name = ?` |
| 3. A script in a message | a program in the browser of the staff | write text as text: `html.escape(...)` |
| 6. `../settings.env` | a way out of the folder | work out where it really leads, then check if that is inside |
| 7. "My logo is at http://…" | a visit by our server | only allowed addresses, or let them upload the picture |

(If you think of Module 6 now: yes. An instruction hidden in an e-mail to the AI is the same mistake again. And there is no perfect `escape` for it. That is why the agent has limits outside of the model.)

## The server never asked

The next holes are not clever at all. The server simply did not check.

**2. The number in the address.** You are Asha, and `/invoices/101` is yours. What is `/invoices/102`?

```text
asha reads an invoice of Ravi Kitchenware: {"id":102,"user_id":2,"number":"RK-0077","amount_paise":9175000, ...
```

The program asked "are you logged in?" and not "**is this yours?**" This is the most frequent hole in real programs, because no scanner finds it. A scanner does not know what belongs to whom. The repair belongs into the query itself: `WHERE id = ? AND user_id = ?`. And the answer is the same for "does not exist" and "is not yours", or the thief learns which numbers exist.

**8. One field too many.** The page sends `{"phone": "98..."}`. You send `{"phone": "98...", "role": "staff"}`. The program changes everything it gets. The repair is a list of what *may* be changed, not a list of what may not.

**9. Try until it fits.** 90 passwords in a second, and nobody stops you. Five tries are free, then one every half minute. That does not disturb any person, and it turns seconds into weeks.

## Secrets that are none

**4. Fast passwords.** The portal keeps passwords as MD5. It is a one-way function, so what is the problem? It is *fast*. If somebody steals a backup, they try millions of words per second:

```text
2 of 3 passwords after a few milliseconds: sunrise123, monsoon2024
```

You want a function that is slow on purpose (`scrypt`, `argon2`), and a bit of random text for each person, the **salt**, so that equal passwords look different.

**5. A signature with a weak secret.** The token is signed with the secret `portal`. You need no server to guess that. You take your own token and try words at home, until the signature fits. Then you write your own token: `"role": "staff"`. The repair has two halves: a long random secret that is not in the code, and a role that comes from *our* database.

**10. The door for the programmers.** `/debug/config` shows all secrets. It was "only for testing". And when the program stumbles, it shows its own source code to the visitor. Outside, people get a number. The details stay in our log.

## The worst one

Number 7 deserves its own picture. The portal lets a supplier type in the address of their logo, and the *server* fetches it.

![Our server goes shopping for the thief](../images/ssrf.png)

Each server in AWS can ask a special address, `169.254.169.254`, for its own keys. Only the server itself can reach it. So the thief says: "My logo is at `http://169.254.169.254/...`", and our server politely fetches its own keys and shows them.

```text
the AWS keys of the server: {"RoleName": "portal-server", "AccessKeyId": "ASIA-PRETEND", ...
```

This is called **SSRF**. In 2019 a big American bank lost the data of about 100 million people in this way. Three walls against it, and you have all three:

1. The program fetches only from the outside, over https, and does not follow a "please go on to …"
2. IMDSv2: the address answers only somebody who first asks for a ticket with a `PUT`. A simple "fetch this" cannot do that. (Modules 9 and 11 switched it on: `http_tokens = "required"`.)
3. The role of the server may do only a few things. If the keys are stolen, they open little.

One of them would be enough, on a good day. **Never build so that everything depends on one wall.**

## Try it

Read `project/leaky-portal/portal.py` for ten minutes, before you start any attack. How many of the ten do you see with your own eyes?

## What goes wrong

- **A filter for bad words.** You forbid `<script>`, they write `<img onerror=...>`. Do not hunt for bad data. Treat all data as data.
- **A check in the browser.** It is for comfort. The thief does not use your page.
- **One hole repaired, the pattern left.** If one query is glued together, search for all: `grep -n 'f"SELECT'`.

## Remember

- Data must never become a command.
- Ask "is this yours?" at each single request.
- Several thin walls are better than one thick one.

## Check yourself

**1. Why does no scanner find hole number 2?**

<details>
<summary>Answer</summary>

Technically everything is right: a logged-in person asks, and the server answers with 200. Only somebody who knows that the invoice belongs to Ravi sees the mistake. A test with two different people finds it.

</details>

**2. Your passwords are kept with SHA-256. A colleague says: "That is a strong one." Is he right?**

<details>
<summary>Answer</summary>

Strong, but fast. It is made to be fast. For passwords you need a slow one with a salt: scrypt, argon2 or bcrypt.

</details>

**3. IMDSv2 is switched on. Do you still have to repair the logo?**

<details>
<summary>Answer</summary>

Yes. The thief can still use our server to look at other addresses inside the network: the database, the gateway, an admin page. IMDSv2 protects only the keys.

</details>

Next: [Lesson 13.3, Who may do what?](03-who-may-do-what.md)
