# Quiz: Module 3

*20 questions, about 20 minutes. Answer first, then open the solution. 16 right answers are a good result. Below 12, read the lessons again that are named in the answers.*

## The promise

**1.** The order is already shipped, and somebody wants to cancel it. Which answer?

- a) 400
- b) 409
- c) 500

<details>
<summary>Answer</summary>

**b.** The request is fine, but it does not fit the present state. (Lesson 3.1)

</details>

**2.** The app sends the price of the product together with the order. What does a good server do?

<details>
<summary>Answer</summary>

It refuses the field and looks up the price itself. The client says what it wants, the server decides what is true. (Lesson 3.1)

</details>

**3.** What is wrong with `200 {"success": false}`?

<details>
<summary>Answer</summary>

Monitoring, retries and other programs look at the number and think that all is well. (Lesson 3.1)

</details>

**4.** When may the customer hear "Your order is placed"?

- a) When the request has arrived
- b) After the commit
- c) After the e-mail was sent

<details>
<summary>Answer</summary>

**b.** Commit first, answer second. (Lesson 3.2)

</details>

**5.** Why may not even the manager set an order to "paid"?

<details>
<summary>Answer</summary>

Then there would be a paid order without a payment. Only the signed message of the payment partner counts. (Lesson 3.2)

</details>

## At the same moment

**6.** What is a race condition, in one sentence?

<details>
<summary>Answer</summary>

The result depends on who is faster, because somebody decides on a number that is already old. (Lesson 3.3)

</details>

**7.** Which of these is safe for the last pan?

- a) `if stock > 0: stock = stock - 1` in Python
- b) `UPDATE stock SET n = n - 1 WHERE n > 0` and look at the number of changed rows
- c) A lock in the Python program

<details>
<summary>Answer</summary>

**b.** Condition and change are one step in the database. A lock in the program ends when there are two copies of it. (Lesson 3.3)

</details>

**8.** The race test is green on your laptop with SQLite. What does that prove?

<details>
<summary>Answer</summary>

Little. SQLite lets only one writer in, so this mistake cannot show. Test with PostgreSQL. (Lesson 3.3)

</details>

**9.** Why does `reserve` go through the products in sorted order?

<details>
<summary>Answer</summary>

So two baskets never wait for each other in a circle (deadlock). (Lesson 3.3)

</details>

**10.** The app got no answer to "place order". What do you know?

- a) The order does not exist
- b) The order exists
- c) Nothing

<details>
<summary>Answer</summary>

**c.** That is why it tries again with the same idempotency key. (Lesson 3.4)

</details>

**11.** Key, version, `UPDATE ... WHERE`. Which one helps when Arjun decides on an old page?

<details>
<summary>Answer</summary>

The version (optimistic locking). (Lesson 3.4)

</details>

## Money

**12.** How do you know that a webhook comes from the payment partner?

<details>
<summary>Answer</summary>

From the signature (HMAC) over the exact bytes and the time, made with a secret that only both sides know. (Lesson 3.5)

</details>

**13.** The same payment message comes three times. What do you answer?

- a) 200 each time, but do the work only once
- b) 409 for the second and third
- c) 500, so that it stops

<details>
<summary>Answer</summary>

**a.** Otherwise the partner calls again and again. (Lesson 3.5)

</details>

**14.** Money arrives for an order that was just cancelled. What do you do?

<details>
<summary>Answer</summary>

Keep the payment in the books, leave the order cancelled, and ask for a refund automatically. (Lesson 3.5)

</details>

## Events and live

**15.** What does the outbox pattern solve?

<details>
<summary>Answer</summary>

The gap between "save" and "tell". The event is saved in the same transaction and sent later, as often as needed. (Lesson 3.6)

</details>

**16.** What is a dead-letter queue for?

<details>
<summary>Answer</summary>

Messages that fail again and again go into it, so they do not block the others, and a person can look at them. (Lesson 3.6)

</details>

**17.** Why does the token not belong in the address of the WebSocket?

<details>
<summary>Answer</summary>

Addresses are written into many log files. It goes into the first message. (Lesson 3.7)

</details>

## Safe and visible

**18.** What is the difference between a signed and an encrypted token?

<details>
<summary>Answer</summary>

Everybody can read a signed one, but nobody can change it unnoticed. So put nothing secret into a JWT. (Lesson 3.8)

</details>

**19.** The database is away for a minute. What should `/healthz` and `/readyz` say?

<details>
<summary>Answer</summary>

`/healthz`: alive. `/readyz`: not ready. A restart would not help, but no new visitors should come. (Lesson 3.9)

</details>

**20.** The median is 100 ms, p99 is 2.9 seconds. Is that good?

<details>
<summary>Answer</summary>

No. One of a hundred waits nearly three seconds. With 20,000 orders a day that is 200 customers. (Lesson 3.9)

</details>
