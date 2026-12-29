# Black Friday: 50 times the traffic without losing an order

*A worked example, a little shortened. The numbers come from the simulations and the rehearsal in this module.*

| | |
|---|---|
| **Author** | The FDE team |
| **Status** | in review until 7 October 2027 |
| **Decides** | Priya Raman |
| **Read by** | Daniel Fernandes, Harish Iyer, Grace Thomas, Sofia Khan |

> **In three sentences:** we put a cache, a limit and a queue in front of the backend and leave the database as it is. It costs about 1,000 USD more in November and six weeks of work. We need the yes on 7 October, because nothing is changed any more from 12 November on.

## 1. The problem

On 26 November 2027 we take part in Black Friday for the first time. Marketing expects 50 times our normal traffic. Today one copy of the backend survives 130 requests per second, and 2,000 will come. In our rehearsal at a tenth of the size half of the pages failed, and 11 of 32 customers saw an error for an order that was saved. They would order again.

## 2. What it must do, and what it need not

| Must | Need not (this time) |
|---|---|
| Show products and prices | Recommendations, order history |
| Accept each order, exactly once | Tell the customer in the same second that it is paid |
| Go on accepting orders when the backend is away for a minute | Survive the loss of a whole region (Module 12) |

| Data | May be how old? | Agreed with |
|---|---|---|
| Product, picture | 1 hour | Priya |
| Price on the page | 5 minutes. When paying, the current one counts | Priya |
| "Only 3 left" | 10 seconds | Arjun |
| Reservation when paying | 0 | |

**In an emergency we drop, in this order:** recommendations, search filters, order history, fresh prices. **Never:** accepting orders.

## 3. The envelope

| Number | Value | Where it comes from |
|---|---|---|
| Requests per second | 40 normal, 2,000 peak | measured in September / forecast of marketing (last year 20 announced, 11 came) |
| of these, that change something | 2%, 40 per second | measured |
| Orders | 11.6 per second, 35 in the busiest minute | 20,000 per day x 50, times 3 |
| One backend copy | 130 per second, we use 60% | load test, Module 3 |
| Backend copies | 26 without a cache, 2 with one | calculated, 95% from the cache |
| Data | 11 GB per year | calculated |

## 4. The design

![What changes](../../images/redesign.png)

**A page:** CloudFront gives pictures. The price comes from the cache. If it is older than 5 minutes, the visitor still gets it, and one request fetches the new one.

**An order:** the shop puts it into a queue and says "We have it". A worker reserves, charges and confirms. The ticket is the key, so nothing happens twice.

**One that fails:** after three attempts it goes into a box, an alarm rings, and Sofia's team calls the customer.

**A limit** in front of the backend lets at most 50 requests wait. Number 51 hears "Please try again in a moment".

## 5. What else we considered

| Option | For it | Against it | Why not |
|---|---|---|---|
| Do nothing | free | half of the pages fail | |
| 26 larger servers for a week | no new code | the database stands behind all of them, and an outage still loses orders | does not solve the second problem |
| Split the database | sounds future-proof | months of work, everything more difficult for ever | 138 requests per second and 11 GB do not need it |

## 6. What can go wrong

| If this fails | the user sees | we notice through | we do |
|---|---|---|---|
| Cache | slower pages, some "please try again" | alarm on the hit rate | restart, warm it with 500 products |
| Backend, for some minutes | prices from the last hour, orders are accepted | health check | restart. The queue catches up |
| Worker | the confirmation comes late | age of the oldest order above 5 minutes | more workers |
| Queue | "Please try again" when buying | error rate | buying without a queue (switch) |

**The weakest point:** the payment partner. Its limit for that day is not yet confirmed in writing.

## 7. How do we know that it works?

At a tenth of the size, on one machine, step by step:

| | Pages delivered | Orders saved, backend away for 3 s |
|---|---|---|
| Today | 54% | 19 of 32 |
| With all protections | 100% (82% during the outage) | 32 of 32 |

Not shown: the real network, the limits of our AWS account, real people who press the button three times. A rehearsal in full size takes place on 4 November at 4 in the morning.

## 8. Cost, time and the way back

| Step | Until | Useful alone? | The way back |
|---|---|---|---|
| 1. Limit in front of the backend | 14 October | yes | a setting |
| 2. Cache for prices | 24 October | yes | a setting |
| 3. Queue for orders | 5 November | yes | a setting, tested on 6 November |
| 4. Freeze | 12 November | | |

In November about 1,000 USD more, afterwards about 40 USD per month for the cache and the queue. (Estimates. Module 11 calculates them properly.) At night: one new alarm, "oldest order waits too long".

## 9. Open questions

| Question | Who finds out | Until |
|---|---|---|
| Limit of the payment partner on 26 November | Grace | 11 October |
| What did marketing's forecast include? | Priya | 11 October |
| Why did the cache of 2019 fail? | Harish | done: nobody could empty it. We now have a button for it |
