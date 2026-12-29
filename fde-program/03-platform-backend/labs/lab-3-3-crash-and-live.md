# Lab 3.3: The crash and the live screen

| | |
|---|---|
| **Time** | 60 minutes |
| **Cost** | 0. Everything runs on your computer |
| **You need** | Lab 3.1, lessons 3.6 to 3.9 |
| **You learn** | To prove that no event gets lost, and to read what your server tells you |

## Step 1: A relay that sleeps

Normally the relay looks for new events five times a second. We let it sleep for 30 seconds, so we can hit the gap. Start the server like this:

```bash
MERIDIAN_RELAY_SECONDS=30 uvicorn app.main:app
```

In a second window, log in as in lab 3.1, step 2, and place an order with a new key. Then ask how many events are waiting:

```bash
curl -s localhost:8000/metrics | grep "^outbox"
```

```text
outbox_events_waiting 1.0
outbox_oldest_event_seconds 4.2
```

The order is saved, and nobody has heard of it yet. If you see 0, the relay has just been awake. Place another order.

## Step 2: Pull the plug

```bash
pkill -9 -f "uvicorn app.main:app"
```

Now a normal start, `uvicorn app.main:app`, and after a second:

```bash
curl -s localhost:8000/metrics | grep "^outbox"
```

```text
outbox_events_waiting 0.0
outbox_oldest_event_seconds 0.0
```

Sent. Nobody repaired anything.

**Question 1.** Imagine `send(event)` had been a simple call after the commit. What would be missing now?

## Step 3: Watch a day

Window 2:

```bash
python tools/watch.py
```

Window 3:

```bash
python -m app.simulate --rate 3 --seconds 20
```

```text
connected as arjun, last event is 235
   249  order.placed       order 106238  by priya
   250  order.delivered    order 105926  by arjun
```

Note the last number. Stop `watch.py`, let the simulation run again, and connect with that number:

```bash
python tools/watch.py --after 252
```

Everything you slept through comes first.

## Step 4: The server restarts

Leave `watch.py` running and restart the server. What does `watch.py` do? It ends with an error: it was not taught to come back. In Module 4 you teach it to the browser.

## Step 5: Find a request

Sofia says: "At this moment a customer got an error." Make one, and look at the headers:

```bash
curl -si localhost:8000/api/orders/999999 -H "$AUTH" | grep -iE "^HTTP|x-request-id|code"
```

Copy the id, and look for it in the window of the server. You find the time, the route, the person and how long it took. That is your two-minute answer.

## Step 6: Guess a password

```bash
for i in $(seq 8); do curl -s localhost:8000/api/auth/login -H 'Content-Type: application/json' \
  -d "{\"username\":\"arjun\",\"password\":\"guess$i\"}"; echo; done
```

From which try on does the answer change? Now try the **right** password for Arjun. What happens, and is that good?

## You are finished when

- [ ] an event has survived `kill -9`
- [ ] you have seen events that you slept through
- [ ] you found one request by its id

## If something does not work

| What you see | What to do |
|---|---|
| `No module named websockets` | The environment is not active, or `pip install -r requirements.txt` is missing |
| `not_logged_in` | `$AUTH` is empty in this window. Lab 3.1, step 2 |
| `pkill` does not exist (Windows without WSL) | Close the window of the server with the X |

## Clean up

Stop everything with Ctrl+C.

**Answer to question 1.** The order would exist, but no event. The stock watcher would not order new goods, and no screen would show it. And nobody would notice, because there is no error either.

**To step 6:** the right password has to wait as well, up to 30 seconds. That is the price: an attacker can annoy Arjun. Tell the customer about it before you build it.
