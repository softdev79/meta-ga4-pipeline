# Lesson 9.5: Addresses and ways

*Reading: 12 minutes. You need: lesson 9.1.*

A parcel goes from Pune to a house in Kochi. On it stands an address. The driver in Pune does not know the house. They know only: "Kochi? Then to the big hub." There the next one knows a bit more. Nobody knows the whole way, and it arrives all the same.

This is how the internet works. If you have understood the parcel, you have understood 80 percent.

## The house, the street, the door

![Meridian's network](../images/network.png)

**The address.** `10.20.1.10` is one computer. Four numbers from 0 to 255.

**The street.** `10.20.1.0/24` is a **subnet**, all addresses that begin with `10.20.1.` The number behind the slash says how much of it is fixed: 24 bits, that is three of the four numbers.

| Written | Fixed | Addresses |
|---|---|---|
| `10.20.0.0/16` | 10.20 | 65,536 |
| `10.20.1.0/24` | 10.20.1 | 256 |
| `10.20.1.10/32` | everything | 1 |
| `0.0.0.0/0` | nothing | all |

The larger the number, the smaller the street. `0.0.0.0/0` means everybody in the world. If you see it in a firewall, look twice.

**The door.** On one computer there are many programs. The **port** says which one: 443 websites, 5432 PostgreSQL, 22 SSH, 8000 our backend.

## Inside and outside

Some addresses exist only inside a house: `10.…`, `192.168.…` and `172.16.…` to `172.31.…` There are millions of `192.168.1.5`, one is probably your phone. Nobody on the internet can reach them. This is good for a database, it should not be found.

But the database needs updates. How does it get out, if nobody knows the way back to it?

**NAT.** A router at the edge writes its own address on the parcel, remembers who has sent it, and gives the answer back inside. We can watch it. The database `10.20.2.10` loads updates, and we listen at the other end:

```text
IP 203.0.113.10.42984 > 192.0.2.80.80: Flags [S]
IP 192.0.2.80.80 > 203.0.113.10.42984: Flags [S.]
```

The website sees `203.0.113.10`, the router. It never learns of the database. **Out: yes. In: no.** That is what a "private subnet" is.

## Which way?

Each computer has a small list, the **routes**:

```text
$ ip route
default via 10.20.1.1 dev public
10.20.1.0/24 dev public
```

Read from the bottom: "To my own street I go directly. Everything else: to `10.20.1.1`, they will know." The most exact line wins. If the line `default` is missing, the computer can only talk to its neighbours. That is ticket 1 in lab 9.3.

On AWS it is exactly the same. A subnet is "public" for one single reason: its route table has a line `0.0.0.0/0 → internet gateway`.

## Names

Nobody remembers numbers. **DNS** is the telephone book: you ask for a name, you get an address.

```text
$ dig +short db.meridian.internal
10.20.2.10
```

Two things to know. Inside a company there is often **another book** than outside: `db.meridian.internal` exists only there. And everybody keeps the answer for a while (**TTL**). So if you move a server, some people still go to the old address for an hour. Make the TTL short *before* the move.

## Three packets, and hello

With **TCP** both sides first say hello. Then they number the packets, and what is lost is sent again:

```text
198.51.100.10 > 10.20.1.10.8000: Flags [S]      hello?
10.20.1.10.8000 > 198.51.100.10: Flags [S.]     hello! I hear you
198.51.100.10 > 10.20.1.10.8000: Flags [.]      good, let us begin
```

If you see only the first line again and again, then nobody is answering. You know at once: the problem is the network or a firewall, and not the program.

On top of it comes **TLS**, the envelope: nobody on the way can read the letter, and a certificate proves that you are talking to the right one. On top of that comes HTTP, which you know since Module 3.

## Try it

```bash
ip -br addr; ip route
dig +short github.com
curl -sv https://github.com -o /dev/null 2>&1 | head -20
```

What is your address? Which router do you use? Find the name lookup, the hello and the certificate in the last output.

## What goes wrong

- **Two networks with the same addresses.** The office has `10.20.0.0/16` and the cloud has it, too. You can never connect them. Choose addresses before you build, and write them down.
- **A database with a public address**, "just for the weekend".
- **"It is DNS."** Surprisingly often it is.

## Remember

- Address, street (/24), door (port). `0.0.0.0/0` is everybody.
- Nobody knows the whole way. Everyone knows the next one.
- NAT: out yes, in no.

## Check yourself

**1. Are `10.20.1.10` and `10.20.2.10` in the same /24? And in the same /16?**

<details>
<summary>Answer</summary>

Not in the same /24, the third number is different. In the same /16, yes: both begin with 10.20.

</details>

**2. Why can the database load updates although nobody on the internet can reach it?**

<details>
<summary>Answer</summary>

The router replaces the sender with its own address and gives answers back inside. Nobody outside can begin a connection.

</details>

**3. What makes a subnet "public" on AWS?**

<details>
<summary>Answer</summary>

Its route table has a way to the internet gateway for `0.0.0.0/0`.

</details>

Next: [Lesson 9.6, Where does it break?](06-where-does-it-break.md)
