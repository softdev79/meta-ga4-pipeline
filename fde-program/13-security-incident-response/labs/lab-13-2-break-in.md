# Lab 13.2: Break in

| | |
|---|---|
| **Time** | 5 hours, better on two days |
| **Cost** | 0 |
| **AWS services** | none. The "keys of the server" come from a pretend service on your computer |
| **You need** | Python, lesson 13.2 |
| **You learn** | How ten break-ins feel, and how to close each hole |

> [!WARNING]
> The portal is broken on purpose. It listens only on `127.0.0.1`, so nobody else can reach it. Never put it on a server. And never try these things on a system without a written permission.

## Step 1: Start it

```bash
cd fde-program/13-security-incident-response/project/leaky-portal
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

```text
The portal is open at http://127.0.0.1:8600/docs  (asha / sunrise123)   Stop it with Ctrl+C
```

Open that address. Log in as Asha with `/login`, and copy the token. It is the value for `authorization` in the other calls, with `Bearer ` in front. Look at your invoices. Change your phone number. Everything works. The agency was not lazy.

## Step 2: By hand

Do the first three with your own fingers, before you use the tool. In a second terminal:

```bash
curl -s http://127.0.0.1:8600/login -H 'Content-Type: application/json' -d "{\"name\": \"neha' --\", \"password\": \"whatever\"}"
```

You get a token of Neha, who works for Meridian. Then the foreign invoice, as Asha:

```bash
TOKEN=$(curl -s http://127.0.0.1:8600/login -H 'Content-Type: application/json' -d '{"name": "asha", "password": "sunrise123"}' | python3 -c 'import json,sys; print(json.load(sys.stdin)["token"])')
curl -s http://127.0.0.1:8600/invoices/102 -H "Authorization: Bearer $TOKEN"
```

And the file that is not meant for you:

```bash
curl -s "http://127.0.0.1:8600/download?file=../settings.env"
```

```text
SMTP_PASSWORD=pretend-mail-password
```

How long did you need for the three? Write it down. It is a good sentence for Meera.

## Step 3: All ten

```bash
python attack.py list
python attack.py all
```

```text
 1. Log in without a password. The name contains a piece of SQL
    OPEN    I am logged in as neha (staff), and I do not know her password
...
 9. Try passwords until one fits
    OPEN    ravi has the password "monsoon2024", found after 90 tries, and nobody stopped me
10. Look for a forgotten door for programmers, and make the server stumble
    OPEN    a page with all secrets and the source code in an error message

10 of 10 open
```

Read the code of each attack in `attack.py`. They are all shorter than ten lines.

## Step 4: Close them

Now you are the builder. Work in `portal.py`. For each hole, always the same four steps:

1. `python attack.py N`: open
2. Find the line. Write in one sentence *why* it is open
3. Repair it, start `run.py` again
4. `python attack.py N`: closed. Then the tests, because the honest visitors have to be able to work as before:

```bash
python -m pytest -q tests
```

A good order: 1, 2, 8, 6, 3 (short repairs), then 10, 9, 4, 5, and 7 at the end.

> [!TIP]
> Do not close hole 7 by removing the logo, or hole 9 by locking Ravi out for ever. The tests check the normal use, too. A shop that is closed is safe, but it sells nothing.

Commit after each hole, with the reason in the message. That is a nice page in your portfolio.

## Step 5: Compare

```bash
python run.py --solution
python attack.py all
```

`0 of 10 open`. Now read `solution/portal.py` next to yours. The numbers in the comments are the numbers of the holes. Where did you do it differently? Is yours better? For hole 9 in the solution, a new question: can somebody lock out Ravi on purpose, by trying wrong passwords every 30 seconds? What would you do about it?

## Step 6: Is our own system better?

Take the ten holes as a list, and look at the backend of Module 3. For each one, find the line that prevents it, or be shocked. Write down file and line. You need them for the readiness review.

## You are finished when

- [ ] `attack.py all` says `0 of 10 open` for your own version
- [ ] All tests are green
- [ ] You can explain each hole to a person who does not program, in one sentence
- [ ] You have ten lines of proof for the backend of Module 3

## If something does not work

| What you see | What to do |
|---|---|
| `The portal does not run` | `run.py` must keep running in another terminal |
| Still open after your repair | Did you start `run.py` again? It does not reload by itself |
| `Address already in use` | An old `run.py` is still running somewhere |
| Hole 4 cannot be closed | The tests make a fresh database with your `keep()`. Is the function slow and salted, and does `login` compare in the new way? |

## Clean up

Stop `run.py` with Ctrl+C. The database in `build/` is made new at each start.

Next: [Lab 13.3, Who has a key?](lab-13-3-who-has-a-key.md)
