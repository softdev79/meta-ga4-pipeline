# Lesson 9.7: Closing the doors

*Reading: 10 minutes. You need: lessons 9.3 and 9.5.*

Now you know `shop-1`. What would a stranger find there? Do not ask your feeling, ask a program that compares the server with a list:

```bash
sudo ./ops-kit/audit.sh --allow "22 8000"
```

```text
FAIL  ssh-root         root can log in over SSH
FAIL  ssh-password     SSH accepts passwords
FAIL  second-root      another account has all rights of root
FAIL  sudo             root rights without a password: shopadmin
FAIL  open-ports       these ports are open to others, but not on the list: 9000
FAIL  firewall         no firewall, or it lets everything in
FAIL  updates          nobody installs security updates
FAIL  file-rights      everybody may change: /usr/local/bin/cleanup.sh
FAIL  secrets          everybody can read: /srv/shop/shop.env
...
12 findings
```

Twelve. This server is not an exception, it is an average one that nobody has looked at for three years.

## The list is short

![Before and after](../images/audit.png)

1. **No passwords for SSH, and no root.** Only keys.
2. **Only the ports that somebody needs.** Everything else: closed.
3. **Updates come by themselves.** Most break-ins use holes that were closed months ago.
4. **Secrets readable only for their owner.**
5. **Logs stay, and have a limit.**
6. **No accounts that nobody knows.**

Nothing of it is clever. It just has to be done, on each server, each time. So a script does it.

## First show, then do

```bash
sudo ./ops-kit/harden.sh --allow "22 8000"            # shows what it would change
sudo ./ops-kit/harden.sh --allow "22 8000" --apply    # does it
```

The first call changes nothing. You see each line that would be written. This is a **dry run**, and each script that changes something important should have one. Show it to Harish, and he can say yes with a good feeling.

And a second time?

```text
Nothing to do. This server already follows the rules.
```

You can run it as often as you like. This is called **idempotent**, and you know the idea from Module 2: twice must not hurt.

What does the script *not* do? It does not delete `support2`, and it does not stop the program on port 9000. It cannot know whether somebody needs them. **Machines do the rules, people the exceptions.** You ask Harish, then you do it by hand.

## Do not lock yourself out

You sit in Pune, the server in Virginia. You switch on a firewall over SSH and have forgotten port 22. Click. Nobody will ever get in again.

Everybody who works with servers has done this once. Our script has a button that presses itself:

```text
INFO  The new firewall switches itself off in 2 minutes, in case it locks you out.
Open a SECOND terminal and log in. Does it work? Type yes:
```

First the undo is started, then the dangerous thing. If you do not say yes, everything is as before after two minutes. You can build this for anything that you change over the network. Keep the first terminal open until the second one works.

## The firewall

```text
chain input {
    type filter hook input priority filter; policy drop;
    iif lo accept
    ct state established,related accept
    icmp type { echo-request, destination-unreachable, time-exceeded } accept
    tcp dport { 22, 8000 } accept
}
```

Read it aloud: "Drop everything. **Except:** talks with myself, answers to my own questions, the small helping messages (you remember the catalogue!), and doors 22 and 8000." A list of what is *allowed*. A list of what is forbidden never ends.

One trap that surprises even experts: **Docker goes past it.** If you publish a port with `-p 8000:8000`, Docker writes its own rules, and they come before yours. The port is open although your firewall is closed. Publish on `127.0.0.1:8000:8000` if only the server itself needs it. We come back to it in Module 10.

## On AWS there is a second wall

A **security group** stands in front of the server, and it works before a packet reaches your Linux. Use both. And there you can go further: **no port 22 at all**. With Session Manager the server itself calls AWS, and you get your terminal through this connection. A door that does not exist cannot be broken open.

## Try it

Run `audit.sh` on your own Linux or in WSL. It changes nothing. How many findings? Which ones would you accept, and why?

## What goes wrong

- **The order.** Our script does the updates before the firewall. If the updates fail, it stops, and the firewall is never switched on. It says so loudly, but you must read it. Run the audit again *afterwards*, always.
- **"We have a firewall, so we do not need updates."** The door that is open for customers is open for others, too.
- **`flush ruleset`.** It deletes all rules, also those of Docker and Kubernetes. Use your own table.

## Remember

- Measure first, then change, then measure again.
- First show, then do. Twice must not hurt.
- Before a dangerous step over the network: an undo that starts by itself.

## Check yourself

**1. Why does the script not delete the account `support2` by itself?**

<details>
<summary>Answer</summary>

It cannot know if somebody or something needs it. A person decides about exceptions.

</details>

**2. Your firewall allows only 22 and 443. A container was started with `-p 5432:5432`. Can somebody reach the database?**

<details>
<summary>Answer</summary>

Yes, probably. Docker's own rules come first. Publish on `127.0.0.1` only, or not at all.

</details>

**3. How do you protect yourself before you change a firewall over SSH?**

<details>
<summary>Answer</summary>

With an undo that starts by itself after some minutes, and by testing in a second terminal while the first one stays open.

</details>

Next: [Lesson 9.8, Scripts for the night](08-scripts-for-the-night.md)
