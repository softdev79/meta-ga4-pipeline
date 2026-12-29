# Lesson 3.7: Live, without pressing F5

*Reading: 11 minutes. You need: lesson 3.6.*

In Arjun's office there is a big screen. Until now somebody presses F5 every few minutes. "Can it not simply **show** it when an order comes in?"

## Ask again and again, or listen

With HTTP the browser asks and the server answers. The server can never begin to speak. So there are two ways:

| | Polling | WebSocket |
|---|---|---|
| How | The browser asks every 5 seconds: "Something new?" | One line stays open, both sides may speak |
| Good | Very simple, survives everything | Fast, no empty questions |
| Bad | 30 screens × 12 questions a minute, nearly always "no" | You must look after the line |

Polling is not bad. For a list that changes twice an hour it is the right answer. Arjun's screen changes every few seconds, so we take a **WebSocket**.

It is easy to write a first version:

```python
for client in clients:
    await client.send(message)
```

This works in every tutorial and breaks in every office. Three things happen there.

## 1. Somebody has a slow line

A laptop in the hotel Wi-Fi takes four seconds for each message. The loop waits for it, and all others wait too.

So every client gets **its own small queue**. The sender puts the message into each queue and goes on at once. If one queue is full (200 messages), this client is hopelessly behind. We let it go. It will come back.

## 2. Somebody sleeps

Arjun closes the laptop at noon. At 12:30 he opens it. Thirty minutes of events are missing, and the screen shows a wrong picture without telling anyone.

Every event has a number, and the browser remembers the last one it saw. When it connects again, it says so:

```json
{"token": "...", "after": 235}
```

![Say where you stopped reading](../images/live.png)

The server first sends everything after 235, then goes on live. If too much is missing (more than 500), it says `"reset": true`: load the page fresh, that is faster.

There is a small, mean gap in this. Between "read the old ones" and "listen to the new ones" an event can fall through. So we do it in the other order: **first join the queue, then read the old ones**, and skip what comes twice.

## 3. The ticket in the address

Many examples do this:

```text
wss://api.example.com/ws?token=eyJhbGciOi...
```

Addresses are written into log files: at your server, at the proxy, at the company of the customer. Now the token is in twenty files. We send it in the **first message**. Who does not send a good one within five seconds is thrown out.

## Two copies of the server

In Module 10 the server runs twice. Copy A delivers the event, but Arjun's screen is connected to copy B. So every copy looks into the events table itself and tells its own screens. We learned this the hard way. In the first test with two copies, 33 of 90 messages arrived.

## Try it

One window shows what the dashboard will hear later:

```bash
python tools/watch.py
```

And in another window you play a normal day:

```bash
python -m app.simulate --rate 3 --seconds 20
```

```text
connected as arjun, last event is 235
   249  order.placed       order 106238  by priya
   250  order.delivered    order 105926  by arjun
   251  order.picking      order 105963  by arjun
```

Now stop `watch.py` with Ctrl+C, let the simulation run once more, and start it with the last number that you saw: `python tools/watch.py --after 252`. Everything you missed comes first.

## What goes wrong

- **The event is the truth.** The screen adds up events and shows a total. One is missed, and the number is wrong for ever. Better: the event says "something changed", and the browser asks for the number again.
- **Everybody comes back at once.** After a restart 300 screens connect in the same second. You know the medicine from lesson 2.7: wait a random time. The browser part comes in Module 4.
- **A line that is dead but looks alive.** Some routers cut quiet lines without a word. Both sides send a small ping now and then (uvicorn does it for us).

## Remember

- Polling is fine for slow things. WebSockets need care.
- One queue per client, and a number to continue from.
- No token in an address. Ever.

## Check yourself

**1. A client is 300 messages behind. Why do we throw it out and not wait?**

<details>
<summary>Answer</summary>

The messages would fill the memory of the server, for one client that cannot follow. It connects again, says its last number and gets what is missing, or loads the page fresh.

</details>

**2. Why does the server join the queue before it reads the old events?**

<details>
<summary>Answer</summary>

An event that comes between the two steps would be in neither of them. In this order it can come twice at most, and twice is easy to notice by the number.

</details>

**3. The customer wants a page with the sales of last month "live by WebSocket". What do you say?**

<details>
<summary>Answer</summary>

Last month does not change any more. A normal page is enough. Ask which decision needs the seconds.

</details>

Next: [Lesson 3.8, Who are you, and may you do that?](08-who-are-you.md)
