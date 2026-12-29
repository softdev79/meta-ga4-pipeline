# Lesson 9.3: Who may what?

*Reading: 9 minutes. You need: lesson 9.1.*

On `shop-1` you find a file:

```text
-rw-r--r-- 1 root root 53 Dec 28 22:59 /srv/shop/shop.env
```

In it stands the key for payments. And in the letters at the beginning stands who can read it: everybody.

## Nine letters

![How to read the nine letters](../images/rights.png)

Three groups of three: the **owner**, the **group**, and all **others**. In each group: **r**ead, **w**rite, e**x**ecute. A minus means no.

As numbers it is shorter: read is 4, write 2, execute 1. You add them:

| Number | Letters | For |
|---|---|---|
| 600 | `rw-------` | secrets, keys |
| 640 | `rw-r-----` | settings that a group must read |
| 644 | `rw-r--r--` | normal files |
| 755 | `rwxr-xr-x` | programs, folders |
| 777 | `rwxrwxrwx` | a mistake |

For folders `x` means "may go in". So a folder needs it, or nobody comes through.

```bash
chmod 600 /srv/shop/shop.env
```

But can the shop still read it? Good question. Under systemd (next lesson) the *system* reads the file as root and gives the values to the program. The program itself does not need any right to this file. That is the most elegant way.

## 777 is not a solution

A program says "Permission denied". The first answer on the internet: `chmod 777`. The message is gone, and so is the protection.

On `shop-1` we find `/usr/local/bin/cleanup.sh` with 777. And the timetable starts this file every ten minutes **as root**. So every user on this server can write a line into it, wait ten minutes, and own the whole machine. No hacking needed, only an editor.

The right way: *who* needs *what*? Give that to them, and nothing else.

```bash
sudo chown meridian:ops report.sh && sudo chmod 750 report.sh
```

## Root, and how to borrow it

`root` may do everything, without a question. That is why nobody works as root. You work as yourself, and for a single command you borrow the power:

```bash
sudo systemctl restart shop
```

It has two advantages: you have a second to think, and the log says **who** it was. "root did it" helps nobody.

`shop-1` had two surprises:

```text
shopadmin ALL=(ALL) NOPASSWD: ALL
support2:x:0:0::/home/support2:/bin/bash
```

The first one: `shopadmin` may do everything without a password. The second one is nastier: the user number of `support2` is **0**. For Linux the name does not matter, only the number. 0 is root. A second root with a friendly name, and the password was `support2`.

## An account for each program

Programs get their own accounts, too: without a password, and nobody can log in with them. If a stranger takes over the shop, then they are "shop", and can read only what the shop can read.

```bash
sudo useradd --system --shell /usr/sbin/nologin meridian
```

This is one idea that runs through the whole program: **as few rights as possible**. You have met it in the database (Module 1), with the tools of the agent (Module 6), and you will meet it again in containers and on AWS.

## Keys instead of passwords

Passwords can be guessed, and somebody guesses all day long. Put a server on the internet and look at the log after an hour.

An SSH key has two parts. The **private** one stays on your computer, the **public** one goes to the server. The server asks a riddle that only the private one can solve. There is nothing to guess.

```bash
ssh-keygen -t ed25519          # once, with a passphrase
ssh-copy-id you@server         # brings the public part there
```

On AWS we go one step further and have no SSH at all: Session Manager opens a terminal without an open door (lab 9.5).

## Try it

```bash
find / -xdev -type f -perm -0002 2>/dev/null | head
awk -F: '$3 == 0' /etc/passwd
```

Which files can everybody change? Who has the number 0? There should be nothing in the first list, and one line in the second.

## What goes wrong

- **`chmod -R 777 /`, or without the dot `/`.** Some servers cannot be started any more after this.
- **The private key in the chat.** Then it is not private. Make a new one.
- **One account for all administrators.** Somebody leaves, and everybody needs a new password. Or nobody changes it.

## Remember

- Owner, group, others. Read 4, write 2, execute 1.
- 777 is never the answer. Ask who needs what.
- The number 0 is root, no matter which name stands there.

## Check yourself

**1. What does 640 mean?**

<details>
<summary>Answer</summary>

The owner may read and write, the group may read, others nothing.

</details>

**2. A script with the rights 777 is started by the timetable as root. Why is this so bad?**

<details>
<summary>Answer</summary>

Every user can change the script, and it runs with all rights a few minutes later.

</details>

**3. Why is `sudo` better than logging in as root?**

<details>
<summary>Answer</summary>

You use the power for one command only, and the log shows which person it was.

</details>

Next: [Lesson 9.4, A program that stays alive](04-a-program-that-stays-alive.md)
