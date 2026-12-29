# Lab 3.1: Your first order

| | |
|---|---|
| **Time** | 75 minutes |
| **Cost** | 0. Everything runs on your computer |
| **You need** | Python 3.11 or newer, `curl`. Lessons 3.1, 3.2, 3.4 and 3.5 |
| **You learn** | To use an API with bare hands, and to try to cheat it |

You are the shop app, the payment partner and a thief, one after the other.

## Step 1: Start the backend

```bash
cd fde-program/03-platform-backend/project
python -m venv .venv && source .venv/bin/activate      # Windows without WSL: .venv\Scripts\activate
pip install -r requirements.txt
python -m app.seed
```

```text
  customers    2,000
  products       300
  stock          900
  orders       6,000
  lines       12,906
  payments     5,519
  users            4
Log in as priya (manager), arjun (ops) or sofia (support).  Password: meridian-demo
```

```bash
uvicorn app.main:app --reload
```

Leave this window open. Open `http://localhost:8000/docs` in the browser and look at the list of doors. Then open a second window for the next steps, in the same folder and with the same environment.

## Step 2: Log in

```bash
TOKEN=$(curl -s localhost:8000/api/auth/login -H 'Content-Type: application/json' \
  -d '{"username":"priya","password":"meridian-demo"}' | python -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')
AUTH="Authorization: Bearer $TOKEN"
curl -s "localhost:8000/api/orders?limit=1" -H "$AUTH"
```

```text
{"items":[{"id":106000,"status":"cancelled","customer_id":1314,"city":"Jaipur","warehouse":"BHI", ...}],"next_cursor":"106000"}
```

Now once more without `-H "$AUTH"`. Which code do you get?

## Step 3: Place an order

```bash
curl -si localhost:8000/api/orders -H "$AUTH" -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: my-first-order-1' \
  -d '{"customer_id":1,"payment_method":"upi","lines":[{"sku":"MR-KIT-0058","quantity":2}]}'
```

```text
HTTP/1.1 201 Created
idempotent-replay: false
...
{"id":106001,"status":"placed", ... "warehouse":"GGN","total_paise":182198, ...}
```

Who decided the price? Who decided the warehouse?

Now you are in the tunnel. Press the arrow key up and send **exactly the same** again:

```text
HTTP/1.1 201 Created
idempotent-replay: true
{"id":106001, ...}
```

The same order. Now change the quantity to 3, but keep the key:

```text
{"code":"idempotency_key_reused","detail":"This key was already used for a different request."}
```

## Step 4: Try to cheat

Send each of these with a new key, and note the answer:

1. Add `"unit_price_paise": 100` to the line.
2. `"payment_method": "gold"` and an empty list of lines.
3. `"quantity": 100000`.
4. Ship an order that nobody has paid:

```bash
curl -s localhost:8000/api/orders/106001/status -H "$AUTH" -H 'Content-Type: application/json' -d '{"to":"shipped"}'
```

```text
{"code":"move_not_allowed","detail":"An order that is 'placed' cannot become 'shipped'. Possible: cancelled, paid."}
```

"Possible: paid". Then try `{"to":"paid"}`. You are Priya, the manager. Does it work?

## Step 5: Pay

The pretend payment partner sends signed messages. First the thief, then the customer:

```bash
python -m app.gateway pay 106001 --tamper
python -m app.gateway pay 106001 --late
python -m app.gateway pay 106001 --twice
```

```text
400 {"code": "signature_wrong", "detail": "The signature does not match the message."}
order is now: placed
400 {"code": "signature_too_old", "detail": "The message is too old."}
order is now: placed
200 {"result": "paid"}
200 {"result": "duplicate"}
order is now: paid
```

## Step 6: Two people, one order

Arjun saw version 1 of the order, before it was paid. He presses *Pick*:

```bash
curl -s localhost:8000/api/orders/106001/status -H "$AUTH" -H 'Content-Type: application/json' \
  -d '{"to":"picking","expected_version":1}'
```

```text
{"code":"order_changed","detail":"Order 106001 was changed by someone else (now 'paid'). Reload it and decide again.","version":2,"status":"paid"}
```

## Step 7: Cancel, and look at the money

```bash
curl -s localhost:8000/api/orders/106001/status -H "$AUTH" -H 'Content-Type: application/json' -d '{"to":"cancelled"}' | python -m json.tool | tail -40
```

Find two things in the answer: the `timeline` (order.placed, order.paid, order.cancelled, refund.requested) and `refunds`. Nobody asked for the refund. Who did it, and what is its status?

```bash
python -m app.gateway refund 106001
```

## You are finished when

- [ ] you sent one order twice and there is only one
- [ ] all four attempts to cheat were refused, and you know why
- [ ] you can tell the life of order 106001 from its timeline

## If something does not work

| What you see | What to do |
|---|---|
| `Address already in use` | An old server is still running on port 8000. Find its window and press Ctrl+C |
| `token_expired` or `token_invalid` | Do step 2 again. A new window does not know `$TOKEN` |
| `out_of_stock` in step 3 | Take another product: `curl -s "localhost:8000/api/stock?warehouse=BLR&limit=500" -H "$AUTH"` shows what is there |
| Your numbers are not 106001 | You placed orders before. Use your number |

## Clean up

Stop the server with Ctrl+C. `rm meridian.db*` deletes the practice data, `python -m app.seed` makes it new.

**Question to step 4:** "paid" is refused with `role_not_allowed`, also for the manager. Only the signed message can do that.
