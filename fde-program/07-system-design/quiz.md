# Quiz: Module 7

Twenty questions. Answer aloud or on paper before you open the answer. With 15 right answers you are ready to go on.

## The envelope

**1. A shop has 9 million requests per day. How many per second, on average?**

<details>
<summary>Answer</summary>

About 100. A day has about 100,000 seconds. (Lesson 7.1)

</details>

**2. 500 requests per second arrive and each takes 0.4 seconds. How many are inside at the same moment?**

<details>
<summary>Answer</summary>

200, by Little's law: rate times duration. If it gets slower, more are inside, with the same traffic. (Lesson 7.1)

</details>

**3. One copy survives 130 requests per second. Why do you calculate with 78?**

<details>
<summary>Answer</summary>

60 percent of it. A server at its limit has no room for a surprise. (Lesson 7.1)

</details>

**4. Which question about the numbers do you ask first when marketing says "50 times"?**

<details>
<summary>Answer</summary>

Where does this number come from, and how good was the last forecast? (Lesson 7.1)

</details>

**5. With round robin half of all answers need 48 ms, and one percent need 77 seconds. What happened?**

<details>
<summary>Answer</summary>

One server is slower and gets as much work as the others. Its line grows without an end. (Lesson 7.2)

</details>

## Crowds

**6. What is the condition for running a second copy of a program?**

<details>
<summary>Answer</summary>

It is stateless: nothing that a later request needs lives only in its memory. (Lesson 7.2)

</details>

**7. The hit rate goes from 90 to 95 percent. What does the database notice?**

<details>
<summary>Answer</summary>

Half of the work. It sees what is left: 5 percent instead of 10. (Lesson 7.3)

</details>

**8. What is a cache stampede, and what helps?**

<details>
<summary>Answer</summary>

An entry gets too old, and hundreds ask the database for it at once. Single flight, stale answers and jitter help. (Lesson 7.3)

</details>

**9. What does the answer 202 promise?**

<details>
<summary>Answer</summary>

"I have it, and I will take care of it." Not that it is finished. (Lesson 7.4)

</details>

**10. A queue grows a little every day. Is a queue the right tool?**

<details>
<summary>Answer</summary>

No. It helps against waves, not against a flood. You need more or faster workers. (Lesson 7.4)

</details>

## Protection

**11. Why can a server at 100 percent help nobody?**

<details>
<summary>Answer</summary>

It works on requests of people who already left. A limit for the line keeps it useful. (Lesson 7.5)

</details>

**12. What is the difference between a fixed window and a token bucket?**

<details>
<summary>Answer</summary>

With a fixed window a client can use twice the amount around the change of the minute. A bucket fills drop by drop. (Lesson 7.5)

</details>

**13. 2,000 screens lose the connection at the same moment. Backoff is built in. What is missing?**

<details>
<summary>Answer</summary>

Chance. Without jitter all of them come back together each time. (Lesson 7.5)

</details>

**14. Why is the date a bad shard key?**

<details>
<summary>Answer</summary>

All new data goes into the same database. One burns, the others sleep. (Lesson 7.6)

</details>

**15. Why do we use 64 buckets for 4 databases?**

<details>
<summary>Answer</summary>

With more databases we move whole buckets. No order changes its bucket, and only the needed part moves. (Lesson 7.6)

</details>

## Decisions

**16. The line between two warehouses is broken. Which two things can you choose from?**

<details>
<summary>Answer</summary>

Refuse and stay right, or accept and correct later. The business decides, for each kind of data. (Lesson 7.7)

</details>

**17. What is a saga?**

<details>
<summary>Answer</summary>

Steps in several systems, each with a step back. The order: easy to take back first, hard to take back last. (Lesson 7.7)

</details>

**18. 18 orders were accepted and 29 saved. Which customers worry you?**

<details>
<summary>Answer</summary>

The eleven who saw an error although the order exists. They order again. A key and a queue solve it. (Lesson 7.8)

</details>

**19. What is the heart of a design document?**

<details>
<summary>Answer</summary>

What else was considered, and why it was not chosen. Without it, it is only an opinion. (Lesson 7.9)

</details>

**20. Harish says: "We tried this in 2019. It was a disaster." What do you do?**

<details>
<summary>Answer</summary>

Ask what happened. His experience belongs in the design. (Lesson 7.9)

</details>

Next: [Module 8, Enterprise AI architecture](../08-enterprise-ai-architecture/README.md)
