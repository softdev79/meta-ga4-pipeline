# Lesson 9.6: Where does it break?

*Reading: 11 minutes. You need: lesson 9.5.*

"The shop says that the database does not answer." The database team: "It is running. Look, all green." The web team: "Nothing changed on our side." The network team: "The network is all right."

All three are telling the truth about what they see. And since eleven o'clock nobody can order anything.

This is the hour in which an FDE is worth their money. Not because you know everything, but because you have an **order**.

## Seven questions, from bottom to top

![Seven questions, one after the other](../images/layers.png)

1. **Is the computer there, and does it have an address?** `ip -br addr`
2. **Does it know the way?** `ip route get 10.20.2.10`
3. **Does the other side answer at all?** `ping`
4. **Does the name lead to the right address?** `dig +short db.meridian.internal`
5. **Does a program listen there, and for whom?** `ss -tln` on the other side
6. **Does the door open?** `nc -zv db.meridian.internal 5432`
7. **Does the program answer sensibly?** `curl -v`, `psql`

Go through them **one after the other** and write down the result. If five is good and six is bad, then the problem lies between five and six. You do not guess any more, you make the area smaller.

## Refused, or silent?

The most useful difference of this lesson. A connection can fail in two ways:

| What you see | It means | How long |
|---|---|---|
| `Connection refused` | The computer is there. **Nobody listens** at this door | at once, 4 ms |
| `timed out` | Somebody **throws your packet away**, or nobody is there | seconds to minutes |

"Refused" → is the program running, is the port right, does it listen only on `127.0.0.1`?
"Timed out" → firewall, security group, wrong route.

Now to our case. On the web server:

```text
$ dig +short db.meridian.internal
10.20.2.10                                     # the name is right
$ ping -c1 10.20.2.10
1 packets transmitted, 1 received              # the way is right
$ nc -zv -w3 10.20.2.10 5432
timed out                                      # somebody throws it away
```

On the database server:

```text
$ ss -tln
LISTEN 0  5  0.0.0.0:5432                      # the program listens, for everybody
$ nft list ruleset
    ip saddr 10.20.11.0/24 tcp dport 5432 accept
```

`10.20.11.0`. The web server lives in `10.20.1.0`. **A one too many.** Somebody typed it at eleven. All three teams were right, and the mistake was in a line that none of them had looked at.

## The strangest one

Ticket: "The home page works, but the catalogue never finishes loading."

How can a network let small pages through and not large ones? Each cable has a largest size for packets, the **MTU**, normally 1,500 bytes. Somewhere on the way there is a cable with 1,300. The router there says politely: "Too large, please make them smaller." This message is of the type **ICMP**.

And somebody has forbidden ICMP. "For security." So the message never arrives, the server sends the large packet again and again, and the customer looks at a white page.

You can prove it with two pings:

```text
$ ping -c1 -M do -s 1200 198.51.100.10      1 received
$ ping -c1 -M do -s 1400 198.51.100.10      0 received
```

Small one arrives, large one does not. In the lab it is ticket 8. In real life you will meet it with VPNs. Then you are the only person in the room who has heard of it.

## Look at the wire

If nothing makes sense any more, look at the packets themselves:

```bash
sudo tcpdump -ni any port 5432
```

Do they arrive? Do they leave? Does an answer come back? It does not matter what somebody believes, you see it. On AWS you have the **flow logs** for this: one line for each connection, with `ACCEPT` or `REJECT`.

## Say it so that nobody loses face

Not "The database team has made a typing mistake", but: "Between web and database, port 5432 is closed since 11:04. In the firewall stands `10.20.11` instead of `10.20.1`. Can you change it, and we test together?"

What, where, since when, which line, what next. You were not looking for a guilty person, but for a line. In three weeks they will call you themselves.

## Try it

Close the lesson and write down the seven questions from memory. This list is what remains when you are nervous at night.

## What goes wrong

- **You begin at the top and restart the program.** It takes ten minutes and changes nothing.
- **You test from your own laptop.** You are not the web server. Test from where the problem is.
- **You change three things at once.** It works again, and nobody knows why. Next week it comes back.

## Remember

- Seven questions from bottom to top, and write down each result.
- Refused: nobody listens. Timed out: somebody throws it away.
- Test from where it hurts.

## Check yourself

**1. `Connection refused` after 4 milliseconds. Is it the firewall?**

<details>
<summary>Answer</summary>

Probably not. The other computer has answered that nobody listens at this port. Look there with `ss -tln`.

</details>

**2. It works with `localhost` on the server, but not from outside. "Refused." What do you check?**

<details>
<summary>Answer</summary>

On which address the program listens. With `127.0.0.1` only the server itself can reach it.

</details>

**3. Small pages load, large ones hang. What do you suspect?**

<details>
<summary>Answer</summary>

A cable with a smaller packet size on the way, and somebody blocks the ICMP message that would say so.

</details>

Next: [Lesson 9.7, Closing the doors](07-closing-the-doors.md)
