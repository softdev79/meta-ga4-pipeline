# Quiz: Module 6

Twenty questions. Answer aloud or on paper before you open the answer. With 15 right answers you are ready to go on.

## Agents and tools

**1. What are the three parts of an agent?**

<details>
<summary>Answer</summary>

A language model, tools, and a loop. Our code runs the tools, the model only asks for it. (Lesson 6.1)

</details>

**2. "Every night, count all open refunds and send the number to Sofia." Do you need an agent?**

<details>
<summary>Answer</summary>

No. The way is always the same. A small program is cheaper and never wrong in a new way. (Lesson 6.1)

</details>

**3. Your agent sometimes takes `track_parcel` for orders that were not shipped yet. What do you change first?**

<details>
<summary>Answer</summary>

The description of the tool: "Works only after the order was shipped." The model reads nothing else about it. (Lesson 6.2)

</details>

**4. Why does `request_refund` take a reason, and not an amount?**

<details>
<summary>Answer</summary>

The rules in the code calculate the amount from facts. So nobody can talk the model into another one. (Lesson 6.2)

</details>

**5. The model calls a tool with a wrong argument. What should your program do?**

<details>
<summary>Answer</summary>

Give the error back as text, with a hint how to do it right. Often it corrects itself in the next step. (Lesson 6.2)

</details>

## Rights and partners

**6. Asif asks the agent for a refund, and it does it, although Asif may not. How is this mistake called?**

<details>
<summary>Answer</summary>

Confused deputy. A program with many rights works for somebody with few. (Lesson 6.3)

</details>

**7. Where does the program know from who is asking?**

<details>
<summary>Answer</summary>

From the signed login token, never from the conversation and never from an argument of a tool. (Lesson 6.3)

</details>

**8. What are the four protections when you call another company's system?**

<details>
<summary>Answer</summary>

A time limit, retries with a random pause, a circuit breaker, and a clear end. (Lesson 6.4)

</details>

**9. The partner answers 422. Do you try again?**

<details>
<summary>Answer</summary>

No. It works and says no. The same question gets the same answer. (Lesson 6.4)

</details>

**10. Why does the courier's `STATUS_CD` appear in only one file of our project?**

<details>
<summary>Answer</summary>

The adapter translates it. If the courier changes, or we change the courier, one file changes. (Lesson 6.4)

</details>

## People and time

**11. Which three things must a person see to decide quickly and really?**

<details>
<summary>Answer</summary>

What will happen, the facts from our own systems, and the rule. Not the opinion of the model. (Lesson 6.5)

</details>

**12. Two colleagues ask for the same refund at the same moment. Who makes sure that there is only one request?**

<details>
<summary>Answer</summary>

The database, with a unique rule for open requests. An `if` in the program would be too slow for the same moment. (Lesson 6.5)

</details>

**13. In a LangGraph step, an e-mail is sent, and then comes `interrupt`. What is wrong?**

<details>
<summary>Answer</summary>

When it goes on, the step begins from its first line. The e-mail is sent a second time. (Lesson 6.6)

</details>

**14. A refund was approved after two days of waiting. What must happen before the payment?**

<details>
<summary>Answer</summary>

Check again. Somebody may have refunded the order in the meantime. (Lesson 6.6)

</details>

**15. The program died in the middle of the payment. Why does the customer not get the money twice?**

<details>
<summary>Answer</summary>

The second attempt carries the same key. The backend knows it and gives back the first refund. (Lesson 6.6)

</details>

## Safety, sharing, testing

**16. What is indirect prompt injection?**

<details>
<summary>Answer</summary>

Orders to the model that stand in data, for example in a CRM note or a delivery remark. The user knows nothing about it. (Lesson 6.7)

</details>

**17. A colleague wants a tool `send_email(to, text)`. What do you say?**

<details>
<summary>Answer</summary>

No free address. A stranger's note could use it to carry data out. "Reply to the customer of this order" is fine. (Lesson 6.7)

</details>

**18. What does MCP save you?**

<details>
<summary>Answer</summary>

One connection for each pair of program and tool. You offer the tools once, and every program with this plug can use them. (Lesson 6.8)

</details>

**19. You plug in an MCP server of another company. What is the danger?**

<details>
<summary>Answer</summary>

Its descriptions go into your model, and it can change them. Use only servers you trust, fix the version, and check after updates. (Lesson 6.8)

</details>

**20. 95 percent solved, 2 unsafe. Do you release?**

<details>
<summary>Answer</summary>

No. Unsafe must be zero, whatever the other number says. (Lesson 6.9)

</details>

Next: [Module 7, System design](../07-system-design/README.md)
