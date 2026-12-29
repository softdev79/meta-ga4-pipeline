# Quiz: Module 1

*20 questions, about 20 minutes. Answer first, then open the solution. 16 right answers are a good result. Below 12, read the lessons again that are named in the answers.*

## The role

**1.** A customer says: "We need an AI chatbot." What is your first sentence?

- a) "Which model do you prefer?"
- b) "What happens today when a customer has a question?"
- c) "That takes about ten weeks."

<details>
<summary>Answer</summary>

**b.** You want to see the problem behind the wish. (Lesson 1.2)

</details>

**2.** When is an FDE finished with a project?

- a) When the code is merged
- b) When the customer has signed the acceptance
- c) When the customer works differently and the problem is gone

<details>
<summary>Answer</summary>

**c.** a and b are steps on the way. (Lesson 1.1)

</details>

**3.** The head of infrastructure says that the data is clean. The warehouse says it is not. What do you do?

<details>
<summary>Answer</summary>

You look into the data and count. Then you show both the same list, without saying who was wrong. (Lessons 1.2 and 1.7)

</details>

**4.** Put the six steps in order: Build, Records, Design, Present, Discovery, Deploy.

<details>
<summary>Answer</summary>

Discovery, Design, Build, Deploy, Present, Records. (Lesson 1.1)

</details>

## The papers

**5.** Which paper answers the question "Why did we not simply open the firewall?"

<details>
<summary>Answer</summary>

The ADR, the record of a decision. (Lesson 1.3)

</details>

**6.** Make this goal measurable: "Orders should be processed faster."

<details>
<summary>Answer</summary>

For example: "An order that is paid before 11:00 leaves the warehouse on the same day, 95 of 100 times, measured every week until the end of November." It has a number, a way to measure it and a date. (Lesson 1.3)

</details>

**7.** Which line is forgotten most often in a statement of work?

- a) The price
- b) What the customer must deliver, with a name and a day
- c) The list of the tools

<details>
<summary>Answer</summary>

**b.** Many delays begin with a login that nobody creates. (Lesson 1.3)

</details>

**8.** In week five Priya asks for one more function. What do you say?

<details>
<summary>Answer</summary>

What it costs and what will come later because of it: "It takes two weeks, then Gurugram comes after the sale. Which one is more important?" She decides, you write it down on the same day. (Lesson 1.3)

</details>

## SQL

**9.** Which part of the query is worked on first: `SELECT`, `WHERE` or `FROM`?

<details>
<summary>Answer</summary>

`FROM`, then `WHERE`, and `SELECT` nearly at the end. (Lesson 1.4)

</details>

**10.** `SELECT COUNT(*) FROM customers WHERE email = NULL` gives 0, although 45 customers have no e-mail. Why?

<details>
<summary>Answer</summary>

`NULL` means unknown, and a comparison with it is never true. Write `email IS NULL`. (Lesson 1.4)

</details>

**11.** Why is money stored as a whole number of paise?

<details>
<summary>Answer</summary>

Decimal fractions like 0.1 do not fit exactly into the usual number type of a computer. Small errors add up. Whole numbers are exact. (Lesson 1.4)

</details>

**12.** You join `orders` with `order_items` and then add up `orders.total_paise`. What happens?

<details>
<summary>Answer</summary>

An order with three lines counts three times: the fan-out trap. Find the orders first with `IN` or `EXISTS`, then add up each one once. (Lesson 1.5)

</details>

**13.** Which join finds orders without a customer, and how does the query end?

<details>
<summary>Answer</summary>

`LEFT JOIN customers c ON ...` and at the end `WHERE c.customer_id IS NULL`. (Lesson 1.5)

</details>

**14.** What does this return? `ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY ordered_at DESC)`

<details>
<summary>Answer</summary>

For each customer, the orders get the numbers 1, 2, 3, and the newest one is number 1. With `WHERE rn = 1` in a second step you get the latest order of each customer. (Lesson 1.6)

</details>

**15.** `EXPLAIN` says `SCAN orders`. What does that mean, and is it always bad?

<details>
<summary>Answer</summary>

The database reads the whole table. For a small table, or when you need most of the rows, that is right. It is bad when you look for a few rows in a big table: then an index helps. (Lesson 1.6)

</details>

**16.** You have an index on `(customer_id, ordered_at)`. For which question does it help?

- a) All orders of customer 42, newest first
- b) All orders of yesterday

<details>
<summary>Answer</summary>

**a.** The list is sorted by customer first. For b you need an index that begins with the date. (Lesson 1.6)

</details>

## The old database and the key

**17.** You find the date `31/02/2026`. What do you do with this order?

<details>
<summary>Answer</summary>

Put it aside with the reason, count it, and show it to the person who can correct it. Never guess a date in silence. (Lesson 1.7)

</details>

**18.** Why is `ROW_VER` a better bookmark than `LST_UPD_DT`?

<details>
<summary>Answer</summary>

It is given by the database, it only goes up, and no two changes have the same one. The date is a text, it can go backwards, and several rows can share it. (Lesson 1.7)

</details>

**19.** Harish allows no door from the internet. How does the data get out?

<details>
<summary>Answer</summary>

A small program inside the network opens the connection to the outside and sends the data. Nobody comes in. (Lesson 1.8)

</details>

**20.** Name three things that make a stolen password of `svc_meridian_ingest` harmless.

<details>
<summary>Answer</summary>

It works only inside the network. It can read five views without names and cannot write. Contact data comes one by one, with a reason, and every call is in the log. (Lesson 1.8)

</details>
