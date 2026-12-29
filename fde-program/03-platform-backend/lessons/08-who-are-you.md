# Lesson 3.8: Who are you, and may you do that?

*Reading: 12 minutes. You need: lesson 3.7.*

Meera from InfoSec has two questions about your API. "Who can log in? And what can they do then?"

These are two different things. **Authentication**: who are you? **Authorisation**: may you do that? Most break-ins happen because somebody forgot the second one.

## Passwords that nobody can read

In the old system passwords stand in a table, readable. Everybody with access to the database knows them all. And people use the same password at their bank.

We save no password but the result of a one-way calculation:

```python
salt = os.urandom(16)
digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
```

- **One way.** From the result you cannot calculate back.
- **Salt**: random bytes for every person. Two people with the same password have different results.
- **Slow on purpose.** One check takes some hundredths of a second. Sofia does not notice it. Somebody who tries a billion passwords does.

That is why `md5` or `sha256` alone are wrong here: they are *fast*.

## A ticket for the day

After the login the browser gets a **token** and shows it with every request:

```text
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

Ours is a **JWT**: a small text with name, role and end time, signed by the server. It works like a wristband at a festival. Nobody looks into a list at every door, they only look if the band is real.

Two things to know:

- It is **signed, not encrypted**. Everybody can read it. Put nothing secret inside.
- It is valid **until it ends**. If somebody is dismissed at noon, the wristband still works until the evening. Ours ends after eight hours, one shift. For more dangerous systems take 15 minutes.

And one line that you must never forget:

```python
jwt.decode(token, secret, algorithms=["HS256"], ...)
```

Name the algorithm yourself. Otherwise the token of the attacker decides how it is checked.

## Rights live on the server

| | Look | Place order | Pick, pack, ship | Cancel | Refund |
|---|---|---|---|---|---|
| **support** (Sofia) | yes | yes | no | yes | no |
| **ops** (Arjun) | yes | no | yes | no | no |
| **manager** (Priya) | yes | yes | yes | yes | yes |
| **service** (programs) | yes | yes | no | no | only with a named person |

In the dashboard Arjun does not see the refund button. This is polite, but it is **not protection**. He can open the tools of the browser and send the request by hand. The server says no:

```json
{"code": "role_not_allowed", "detail": "This needs one of these roles: manager, service."}
```

How do you make sure that nobody forgets the check on a new route? With a test that calls **every** route without a token. Only a short list may answer. If somebody adds a route next year and forgets, this test is red. It is worth more than a rule in a document.

## A hundred guesses

An attacker does not need a trick. A program tries passwords, a thousand a minute. So after five wrong tries a name has to wait: one try every 30 seconds.

The order matters. If you check the password first and count afterwards, a hundred requests at the same moment all get through before the counter moves. We count first. A hundred at once:

```text
  7  401  Wrong username or password
 93  429  Too many wrong passwords. Try again in 30 seconds
```

Everything has a price: somebody can annoy Sofia by typing wrong passwords with her name. Better annoyed than robbed. But know it, and say it.

And look at the first answer. "Wrong username **or** password." We do not say which one, and an unknown name takes just as long as a known one. Otherwise the attacker first collects the names.

## Secrets come from outside

The secret that signs the tokens is in an environment variable, not in the code. For your laptop there is a demo value that everybody can read on GitHub. What if somebody forgets to change it?

```python
if self.env == "prod" and secret.startswith("dev-only"):
    raise ValueError("MERIDIAN_JWT_SECRET still has its demo value. Set a real one.")
```

The server does not start. A program that refuses to run is better than one that runs open.

## Try it

Copy your token into a text file and look inside, without any secret:

```bash
python -c "import jwt,sys; print(jwt.decode(sys.argv[1], options={'verify_signature': False}))" "$TOKEN"
```

Then change one letter of the token and call the API with it.

## What goes wrong

- **The number in the address.** `/api/invoices/501` works. So the curious person tries 502. Always check whether **this** person may see **this** thing. In Module 13 you attack such a system yourself.
- **One user for all programs.** When something strange happens, nobody knows who it was. One name for each program.
- **"Internal, so no login."** The internal network is where the attacker sits after the first broken laptop.

## Remember

- Who are you, and may you do that: two questions, both on the server.
- Slow hashes with salt for passwords. Tokens are readable and end.
- A test that knocks at every door is better than a rule.

## Check yourself

**1. Can Arjun change the role in his token to "manager"?**

<details>
<summary>Answer</summary>

He can change the text, but then the signature does not fit any more, and the server refuses it. For a new signature he would need the secret.

</details>

**2. Why is a fast hash bad for passwords?**

<details>
<summary>Answer</summary>

Somebody who has stolen the table can try billions of passwords per second. With a slow one, every guess costs time and memory.

</details>

**3. A button is hidden in the browser for this role. Is the action protected?**

<details>
<summary>Answer</summary>

No. Everybody can send the request without the button. Only the check on the server protects.

</details>

Next: [Lesson 3.9, What happened at 14:05?](09-what-happened.md)
