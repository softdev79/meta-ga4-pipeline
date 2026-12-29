# Lab 9.3: Eight tickets

| | |
|---|---|
| **Time** | 4 hours |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | Linux or WSL2 with `sudo`, or the practice server of lab 9.2. Lessons 9.5 and 9.6 |
| **You learn** | To find a broken place in a network, in a fixed order |

Seven computers, three networks, one internet, everything on your laptop. Each of them has its own addresses, routes and firewall. It uses the same parts of Linux from which containers are made.

## Step 1: Build it

On Linux or WSL2:

```bash
cd fde-program/09-linux-networking-shell/project/netlab
sudo apt install -y iproute2 nftables curl python3 dnsutils tcpdump
sudo ./netlab.sh up
sudo ./netlab.sh map
```

**On a Mac, or if you prefer:** `../practice-host/up.sh`, then `cd /kit/netlab` and leave out the `sudo`.

![The network of the lab](../images/network.png)

## Step 2: Who may reach whom?

```bash
sudo ./netlab.sh test
```

```text
     works?
ok   yes  a visitor opens http://shop.meridian.example
ok   yes  a visitor opens the big page /catalogue
ok   yes  the shop reaches its database (web -> db:5432)
ok   yes  the database server can load updates (db -> updates.example)
ok   yes  the old server in Pune can call the shop (outgoing)
ok   no   a visitor reaches the database directly
ok   no   somebody on the internet reaches the old SQL Server
ok   no   the shop reaches the old SQL Server

0 problems
```

Look at the last three lines. Here "no" is the right answer. A test that also checks what must **not** work is worth double.

## Step 3: Walk around

```bash
sudo ./netlab.sh shell web
```

You are now on the computer `web`. Ask the seven questions of lesson 9.6 while everything is healthy:

```bash
ip -br addr
ip route get 10.20.2.10
ping -c1 10.20.2.10
dig +short db.meridian.internal
nc -zv -w3 db.meridian.internal 5432
curl -s http://localhost:8000
```

Write down the answers. To see what is sick, you must know what is healthy. (`exit` brings you back.)

## Step 4: Watch how an address changes

Terminal 1, somewhere on the internet:

```bash
sudo ip netns exec ml-internet tcpdump -ni cloud -c 3 tcp port 80
```

Terminal 2, on the database:

```bash
sudo ./netlab.sh shell db
curl -s --http0.9 -m 2 http://updates.example
```

```text
IP 203.0.113.10.42984 > 192.0.2.80.80: Flags [S]
IP 192.0.2.80.80 > 203.0.113.10.42984: Flags [S.]
IP 203.0.113.10.42984 > 192.0.2.80.80: Flags [.]
```

The address of the database is `10.20.2.10`. Why does it not appear here?

## Step 5: The tickets

```bash
sudo ./netlab.sh break 1
```

```text
Ticket 1: Customers wait, and then see an error. Yesterday somebody "cleaned up" the web server.
```

For each ticket, 1 to 8:

1. `test` shows what is broken. What do the broken ones have **in common**, and what still works?
2. Go through the seven questions, from the place where it hurts.
3. Write down your suspicion **before** you repair it.
4. Repair, `test`, 0 problems.
5. Write two sentences, as in lesson 9.6: what, where, which line.

If you are stuck for 20 minutes: `hint N`. After 20 more: `answer N`.

| Ticket | Hint about the kind |
|---|---|
| 1, 4, 7 | ways |
| 2, 3 | doors |
| 5 | names |
| 6 | coming back |
| 8 | the strange one |

Between two tickets it is safe to rebuild everything: `sudo ./netlab.sh down; sudo ./netlab.sh up`

## Step 6: With a friend

One breaks something (`break` with a secret number, or by hand), the other searches and speaks aloud while doing it. This is a common exercise in job interviews. Nobody listens for the solution, they listen for your order.

## You are finished when

- [ ] all eight tickets are solved, at most three with the answer
- [ ] you have eight reports of two sentences
- [ ] you can say what "refused" and "timed out" mean without looking it up

## If something does not work

| What you see | What to do |
|---|---|
| `It is already running` | `sudo ./netlab.sh down`, then `up` |
| `Operation not supported` or `nft` complains in WSL | Update WSL (`wsl --update`), or use the practice server |
| Too many problems at once | You have two faults in it. Rebuild |

## Clean up

`sudo ./netlab.sh down` removes everything. Your real network was never touched.

Next: [Lab 9.4, Twenty past one](lab-9-4-twenty-past-one.md)
