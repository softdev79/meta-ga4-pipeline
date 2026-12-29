# Lab 6.2: A refund with a person

| | |
|---|---|
| **Time** | 2 hours |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | The backend (Module 3), the dashboard (Module 4), the copilot (Module 5), lessons 6.3 and 6.5 |
| **You learn** | To connect five programs, and to put a person where the money is |

## Step 1: Five terminals

Now it becomes real. Each program gets its own terminal, always with its own virtual environment:

| Terminal | Folder | Command | Port |
|---|---|---|---|
| 1 | `03-platform-backend/project` | `uvicorn app.main:app --port 8000` | 8000 |
| 2 | `05-production-rag/project` | `python -m copilot serve` | 8100 |
| 3 | `06-agents-integration/project` | `python -m mocks` | 8300 |
| 4 | `06-agents-integration/project` | `python -m agent serve` | 8200 |
| 5 | `04-ops-dashboard/project` | `npm run dev` | 5173 |

Has your backend no orders? `python -m app.seed` in the first folder.

SwiftShip and DeskPoint, the courier and the CRM, are our own small pretend partners. The last digit of an order tells you its story: **6** came three days late, **7** five days late, **8** is lost.

Check the agent:

```bash
curl -s localhost:8200/agent/health
```

```text
{"status":"ok","brain":"offline-planner"}
```

## Step 2: Kavya asks

Open http://localhost:5173, sign in as `sofia` (password `meridian-demo`). On the page *Orders*, filter for *delivered* and find a number that ends with 6 or 7. On the page *Copilot* write, with your number:

> Order 105667 came late. Can the customer get money back?

Then: `Yes please`.

![The agent in the dashboard](../images/screen-agent.jpg)

The grey box shows every tool that was used. Why do we show this to the support team, although they did not ask for it?

## Step 3: Sofia decides

Open *Approvals*. What do you see, and what is missing for a good decision? Press *Approve refund*. Then open the order: the refund stands there, with the name of the person.

Now ask in the chat for the same refund again.

```text
A refund for order 105667 is not possible. This order already had a refund, and the late refund is paid only once. (Refunds policy 3.3)
```

## Step 4: Who may?

In a sixth terminal, in the folder of the agent. Take another late order:

```bash
python -m agent loop "Order 105656 came late, please prepare the refund"
python -m agent approvals
```

```text
9b4292973e1a  order 105656  500.00 rupees  needs manager
    Late delivery. 10% of the order value, at most ₹500. (Refunds policy 3.1)
    - Order 105656 is delivered. The customer paid ₹14,338.07 (upi).
    - Promised for 25 Dec, delivered on 28 Dec: 3 days late.
    - Internal: 4 refunds in 90 days, so a manager decides. Do not tell the customer (limits 2.1 and 2.2).
```

(This happens for customers whose number ends with 4. If yours needs only `support`, try the next late order.) Now, with your own id:

```bash
python -m agent decide 9b4292973e1a approve --as arjun
python -m agent decide 9b4292973e1a approve --as sofia
python -m agent decide 9b4292973e1a approve --as priya
python -m agent decide 9b4292973e1a approve --as priya
```

```text
Not possible: Only support or a manager can decide this.
Not possible: This amount needs the role manager.
paid. Refund 2 was started.
Not possible: Somebody was faster: this request is already paid.
```

Four attempts, one refund. Look into `refunds.py`, function `decide`: in which order are these four things checked?

## Step 5: Two at once

Ask for the same new refund twice, one command after the other. The second time:

```text
Somebody already asked for this refund. ₹500 for order 105786: ...
```

It is not an `if` that prevents this. Find the line in `store.py`. What would happen with an `if`, when two people ask in the same millisecond?

## Step 6: Grace asks why

```bash
python -m agent audit 105656
```

Read the story of the order aloud, as if Grace were sitting next to you. Is one thing missing that she could ask? Write it down.

## You are finished when

- [ ] a refund was asked for in the chat, approved on the page, and stands in the order
- [ ] you have seen the four different answers of `decide`
- [ ] you can show the audit trail and explain each line

## If something does not work

| What you see | What to do |
|---|---|
| *Not connected yet* on the Copilot page | The agent (8200) and the copilot (8100) are not running |
| `401` or *Please log in again* | The backend was started with another `MERIDIAN_JWT_SECRET`. All programs need the same one |
| *Not possible: the customer had to ask within 7 days* | The order was delivered too long ago. Take one from the top of the list |
| No order ends with 6 or 7 | Seed the backend again. The seed always makes fresh orders around today |

## Clean up

Leave all of it running for the next lab. Otherwise stop each one with Ctrl+C. The approvals are in `build/agent.db`. Delete this file to start again from zero.

Next: [Lab 6.3, A bad day](lab-6-3-a-bad-day.md)
