# Quiz: Module 12

Twenty questions. Answer aloud or on paper before you open the answer. With 15 right answers you are ready to go on.

## Promises

**1. What is the difference between RTO and RPO?**

<details>
<summary>Answer</summary>

RTO: how long until we are back. RPO: how much data, counted in time, may be lost. (Lesson 12.1)

</details>

**2. We promise 99.9% in 30 days. How long may everything be dead?**

<details>
<summary>Answer</summary>

About 43 minutes. (Lesson 12.1)

</details>

**3. What do you do with a budget of errors that is always full at the end of the month?**

<details>
<summary>Answer</summary>

Use it: bring out new things faster, or hold game days. Or ask whether you are paying for more than you need. (Lesson 12.1)

</details>

**4. Two servers and a second database hardly made the shop better. Why did "do not wait for the partner" help so much?**

<details>
<summary>Answer</summary>

The partner was the weakest part in the chain that everybody had to wait for. (Lesson 12.1)

</details>

## Copies and backups

**5. When do confirmed orders get lost although there is a copy?**

<details>
<summary>Answer</summary>

When the first database does not wait for the copy, and dies while the last orders are still on their way. (Lesson 12.2)

</details>

**6. Why do we wait for the copy inside a region, but not between regions?**

<details>
<summary>Answer</summary>

Inside, the way is 1 or 2 milliseconds. Between regions each order would wait 200 milliseconds and more. (Lesson 12.2)

</details>

**7. Why does the guard wait for three misses?**

<details>
<summary>Answer</summary>

One miss can be a hiccup of the network. A takeover for nothing is itself an outage. (Lesson 12.3)

</details>

**8. What is split brain, and what prevents it?**

<details>
<summary>Answer</summary>

Two databases both think that they are the boss and take orders. Cutting off the old one first (fencing), and a majority of three or five. (Lesson 12.3)

</details>

**9. The old database is back and knows 41 orders that the new one does not know. What first?**

<details>
<summary>Answer</summary>

Stop it from taking orders, then save the 41 orders into a file. Only then repair it. (Lesson 12.3)

</details>

**10. Somebody deletes all orders by mistake. Why does the second copy not help?**

<details>
<summary>Answer</summary>

It repeats every change at once, also the wrong ones. You need a backup. (Lesson 12.4)

</details>

**11. Why do we restore beside the original and never over it?**

<details>
<summary>Answer</summary>

The shop has taken new orders since the accident. They would be lost. (Lesson 12.4)

</details>

## Bad weather

**12. 400 visitors per second come, 200 can be served. What is the worst rule?**

<details>
<summary>Answer</summary>

Let everybody wait. Then nearly nobody gets an answer in time, although the server works at full power. (Lesson 12.5)

</details>

**13. Who decides what is switched off first in an emergency, and when?**

<details>
<summary>Answer</summary>

The client, on a quiet day, with a list. Not the engineer, at night, in panic. (Lesson 12.5)

</details>

**14. In two regions somebody buys the last piece at the same moment. What happens, and what helps?**

<details>
<summary>Answer</summary>

Both sell it. Give each thing one home: a shelf per region, or a home region per customer. (Lesson 12.6)

</details>

**15. Why do we make the order number from the customer and the key?**

<details>
<summary>Answer</summary>

Both regions then get the same number for the same order, and an order that was sent twice is still one. (Lesson 12.6)

</details>

**16. Which of the four ways into a second region is right for most clients?**

<details>
<summary>Answer</summary>

Backup and restore, or a pilot light. The expensive ways are worth it only if an hour costs a lot. (Lesson 12.6)

</details>

## People

**17. When may an alarm wake somebody up?**

<details>
<summary>Answer</summary>

When a customer feels it, somebody must act now, and the alarm says what to do. (Lesson 12.7)

</details>

**18. What is a burn rate of 10?**

<details>
<summary>Answer</summary>

The budget of the month is used up ten times too fast: it is empty after three days. (Lesson 12.7)

</details>

**19. What do you write down before an experiment?**

<details>
<summary>Answer</summary>

The sentence "We believe ...", with a number, and the way back. (Lesson 12.8)

</details>

**20. A review ends with "human error". What do you ask?**

<details>
<summary>Answer</summary>

Why was it possible? Which change would help even when somebody is tired? (Lesson 12.9)

</details>

Next: [Module 13, Enterprise Sign-Off](../13-security-incident-response/README.md)
