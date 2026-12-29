# Lab 6.3: A bad day

| | |
|---|---|
| **Time** | 90 minutes |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | Lab 6.2 with everything running, lessons 6.4 and 6.6 |
| **You learn** | What your program does when the others do not answer |

## Step 1: 40 percent do not work

Stop the partners (terminal 3) and start them with a bad day:

```bash
MOCK_TROUBLE=0.4 python -m mocks
```

Ask the agent ten times where an order is, with one of your own numbers:

```bash
for i in 1 2 3 4 5 6 7 8 9 10; do python -m agent loop "Where is order 105706?" | tail -1 | cut -c1-90; done
```

Most of them work, only slower. That is the retry. How many did not? Now measure it properly. Save this as `bad_day.py` in the project folder:

```python
from agent.calling import Breaker, Caller, PartnerDown
from agent.partners import SwiftShip

for tries in (1, 2, 3, 5):
    caller = Caller("SwiftShip", "http://127.0.0.1:8300", tries=tries, breaker=Breaker(limit=1000), sleep=lambda s: None)
    ship, good = SwiftShip(caller, "demo-shipping-key"), 0
    for _ in range(200):
        try:
            ship.track(105706)
            good += 1
        except PartnerDown:
            pass
    print(f"{tries} attempt(s): {good / 2:.0f}% of the questions answered")
```

(Use a number of a delivered order from your own database.)

```text
1 attempt(s): 68% of the questions answered
2 attempt(s): 84% of the questions answered
3 attempt(s): 90% of the questions answered
5 attempt(s): 97% of the questions answered
```

Why do we not take 20 attempts? Write two reasons. (One is for the user, one for the partner.)

## Step 2: The fuse

Stop the partners completely. Save as `fuse.py`:

```python
import time
from agent.calling import Caller, PartnerDown

ship = Caller("SwiftShip", "http://127.0.0.1:8300")
for n in range(1, 5):
    start = time.perf_counter()
    try:
        ship.get("/swiftship/v2/track/MRD-105706")
    except PartnerDown as down:
        print(f"call {n}: {(time.perf_counter() - start) * 1000:5.0f} ms  {down}")
```

```text
call 1:   564 ms  SwiftShip does not answer (ConnectError)
call 2:   616 ms  SwiftShip does not answer (ConnectError)
call 3:     0 ms  SwiftShip is resting after many failures
call 4:     0 ms  SwiftShip is resting after many failures
```

Count: how many real attempts were made until the fuse opened? What would happen on the 5th call after 40 seconds?

Now ask in the dashboard for a late order. Is the sentence that the support team sees good enough? Would you know what to do?

## Step 3: The CRM is away, the courier is here

Read `_facts` in `tools.py`. If the CRM does not answer, the refund goes on, but a manager must decide. If the courier does not answer, everything stops. Is this right for Meridian? Write **one** line for each partner: "If X is away, we ..., because ...". This is the first page of your integration runbook, the [template](../templates/integration-runbook.md) has the rest.

## Step 4: Power off, in the middle

Start the partners again, without trouble. Ask for a refund (`python -m agent loop "Order ... came late, please prepare the refund"`), but do not decide yet. Open the *Approvals* page as `priya`.

**Stop the backend** (terminal 1, Ctrl+C). Now press *Approve refund*.

```bash
python -m agent audit YOUR-ORDER
```

```text
08:52:02  priya    approved  9b4292973e1a     ₹500
08:52:03  agent    problem   9b4292973e1a     The Meridian backend does not answer (ConnectError). Will try again.
```

Approved, but not paid. Now make it worse: stop the **agent** too, with Ctrl+C. Then start the backend again, and:

```bash
python -m agent resume
python -m agent resume
python -m agent audit YOUR-ORDER
```

```text
Looked at 1 approved request(s).
Looked at 0 approved request(s).
...
08:52:09  priya    paid      9b4292973e1a     ₹500, refund 2
```

Another program has finished the work. Priya's name is in it, although Priya did nothing more. And the customer got the money **once**. Which two ideas together make this possible?

## Step 5: What if nobody is there to say "resume"?

On your computer you do it by hand. On AWS a clock does it every 15 minutes (lab 6.5). Look for the `Schedule` in `aws/agent.yaml`. In Module 9 you build such a clock on Linux.

## You are finished when

- [ ] you have your own table for 1, 2, 3 and 5 attempts
- [ ] you have seen the fuse open
- [ ] a refund survived two dead programs, and was paid once
- [ ] you have one line per partner for the day on which it is away

## If something does not work

| What you see | What to do |
|---|---|
| 0% at every attempt | Not the bad day: the order does not exist or was not shipped. Take another number |
| `resume` says 1 again and again | The backend is still off, or it answers with an error. Read the audit |
| Everything is *resting* | The fuse is open. Wait 30 seconds |

## Clean up

Delete `bad_day.py` and `fuse.py`. Leave the programs running if you go on.

Next: [Lab 6.4, Plug it in, and attack it](lab-6-4-plug-and-attack.md)
