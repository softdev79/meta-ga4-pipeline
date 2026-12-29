# Game day: 4 November 2027

*Place: test. Present: Harish Iyer, Sofia Khan, two engineers. Leader: Harish. Clock: Sofia. Way back tried: yes*

## In three sentences

We broke seven things, and six times the shop did what we had believed. When the line to the database was cut for 20 seconds, the shop was dark for 45. We changed how the backend starts, and in the second try it was 20.6 seconds.

## The experiments

| # | We broke | We believed (written **before**) | The customers noticed | As believed? |
|---|---|---|---|---|
| 1 | One of the two backends | Nobody notices | nothing | yes |
| 2 | The only copilot | Away for less than 20 s | copilot 2 s | yes |
| 3 | The database | No orders for less than 30 s | no orders for 5 s | yes |
| 4 | The shipping partner | The shop does not care | nothing | yes |
| 5 | The line to the database, 20 s | Orders fail, a few seconds later all is well | **no orders for 45 s** | **no** |
| 6 | A greedy neighbour | Slower, no errors | up to 0.7 s | yes |
| 7 | The whole server off and on | Away for less than 90 s | website 11 s, orders 13 s | yes |

*What did a person in front of the screen really see? In number 3, Sofia saw an empty list of orders, without a message. She said: "I would have told the customer that he has never ordered anything."*

## The surprises

### Surprise 1: 45 seconds instead of 20

- 11:20:00 line cut. 11:20:04 backends start again and look for the database. 11:20:09 they give up and end. 11:20:20 the line is back. 11:20:45 first good answer.
- Why? The backend ended itself when it found no database. And why did that take so long? Kubernetes waits longer after each failure. So the line was back, and everybody was waiting for the next attempt.
- Would we have seen it without a game day? No. Each part alone did the right thing.

### Surprise 2: An empty list looks like the truth

- The dashboard showed "no orders" when it got no answer. Sofia's team would have given wrong information to customers.
- This is not a question of reliability, but of honesty. It is more important than surprise 1.

## What we change

| What? | Who? | Until when? | Experiment repeated on |
|---|---|---|---|
| Dashboard says "We cannot reach the orders at the moment" instead of an empty list | Asha, engineer | 8 November | 9 November, ok |
| Backend stays alive without a database, says "not ready", tries every second | Dev, engineer | 5 November | 5 November: 20.6 s |

## What nobody knew

- The number of PaySwift for emergencies. It was only in Priya's phone. Now it is on page 1 of the plan.
- Who may switch the shop to cash on delivery only. Decided: Priya, or Daniel if she is not reachable.

## Next game day: 3 February 2028

---

*An example for learning. The measurements come from our own drills, people and dates are invented.*
