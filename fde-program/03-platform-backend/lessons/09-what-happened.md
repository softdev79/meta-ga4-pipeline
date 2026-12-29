# Lesson 3.9: What happened at 14:05?

*Reading: 12 minutes. You need: lesson 3.8.*

Sofia calls: "A customer says that at five past two she got an error."

Without preparation you have now a bad afternoon. With it, you need two minutes. The difference has a name: **observability**. Can you find out from the outside what happens inside?

There are three tools, and each answers its own question:

| Tool | Question | Example |
|---|---|---|
| **Metrics** | Is something wrong? | 3% errors since 14:00 |
| **Logs** | What exactly happened? | This request, this error, this person |
| **Traces** | Where did the time go? | 1.6 s, of which 1.5 s waiting for the database |

## A number on every request

Each request gets an id. It is in the answer, in every log line, in the event, and it travels with the message to the worker:

```json
{"ts": "2026-12-14T08:35:38.992+00:00", "level": "INFO", "msg": "request",
 "request_id": "a4ab4cc5ad1b427ea4753dd01cca5de6", "method": "POST",
 "route": "/api/orders", "status": 201, "ms": 1640.5, "user": "priya"}
```

If the customer reads the number from the screen, you search for it and see her whole way through the system. This is a small trace, without any extra tool.

An id from outside is accepted only if it looks harmless: letters, digits, at most 64. It goes into your logs, and whoever may write there without a check can write false lines.

## Four numbers

At `/metrics` the server shows its counters. A program called **Prometheus** collects them every 15 seconds, and **Grafana** draws them. You start both in Module 10. For every service look at four things first:

1. **Traffic**: how many requests?
2. **Errors**: how many of them fail?
3. **Time**: how long do they take?
4. **Fullness**: how full is what runs out first?

And then one or two numbers of the business. "Orders per minute" is the best alarm of all. If it falls to zero on a Tuesday at noon, something is wrong, even when all servers are green.

For our outbox it is `outbox_oldest_event_seconds`: how long has the oldest event been waiting? Normally less than a second.

> [!WARNING]
> Never put an order number or a customer into the name of a metric. Each new value makes a new line in the memory of Prometheus. `/api/orders/{order_id}` is one line. `/api/orders/106001`, `/api/orders/106002` … are thousands, and one day your monitoring falls over before your shop does.

## The average lies

Our load test, 20 clients at once:

```text
              count   median      p95      p99   (milliseconds)
read list       352     68.3    116.3    135.3
place order     171    101.0   1789.1   2883.7
```

**Median** 101: half of the orders were faster than 101 milliseconds. Sounds good. **p99** 2,884: one customer in a hundred waited nearly three seconds. The average hides them. And these are not a few strange people: with 20,000 orders a day it is 200 customers, every day.

Why so slow? This run was with SQLite, where only one can write at a time. The same test with PostgreSQL:

```text
place order     145    239.8    330.3    361.2
```

The middle is slower, because there is a real database behind a network, but the slowest are eight times faster. This is why you look at p99 and not only at the median.

## Are you alive? Are you ready?

Two addresses that look alike and mean different things:

- `/healthz`: **does the program run?** It asks nobody else. If it does not answer, start the program again.
- `/readyz`: **can it work now?** It asks the database. If not, send no visitors for a while.

If you mix them up, this happens: the database is slow for a minute, all servers say "I am sick", all are restarted, and now 20 fresh servers open connections to a database that was already tired.

## When the database is away

We stopped the database while the server was running:

```text
HTTP/1.1 503 Service Unavailable
retry-after: 3
{"code": "database_unavailable", "detail": "We cannot reach our database right now. Please try again in a few seconds."}
```

No 500, no stack trace for the customer, and an honest hint when to come back. After the database had started again, the server worked again **by itself**. Nobody had to restart it. Systems that heal by themselves let you sleep.

## Try it

```bash
curl -si localhost:8000/healthz | grep -i x-request-id
curl -s localhost:8000/metrics | grep orders_placed
```

Then place an order and look again.

## What goes wrong

- **Logs full of customers.** Names, addresses, tokens. Logs are copied to many places and live long.
- **An alarm for everything.** After two weeks nobody reads them. An alarm must mean: *a person must do something now.*
- **Measuring after the first trouble.** Then you have no "before" to compare with.

## Remember

- An id for every request, everywhere.
- Traffic, errors, time, fullness. And one number of the business.
- Look at p99. The average hides the angry customers.

## Check yourself

**1. The average is 80 ms, but customers complain about waiting. What do you look at?**

<details>
<summary>Answer</summary>

p95 and p99, and separately for each route. Probably a small part of the requests is very slow.

</details>

**2. The database is away. What should `/healthz` say?**

<details>
<summary>Answer</summary>

"Alive". The program runs, and a restart does not bring the database back. `/readyz` says no.

</details>

**3. Which number shows that events are saved but not sent any more?**

<details>
<summary>Answer</summary>

The age of the oldest waiting event. It grows with every second, while all other numbers can look perfect.

</details>

You have finished the lessons. Go on with the [labs](../labs/) and then the [project](../project/README.md).
