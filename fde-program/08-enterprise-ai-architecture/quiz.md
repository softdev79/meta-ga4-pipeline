# Quiz: Module 8

Twenty questions. Answer aloud or on paper before you open the answer. With 15 right answers you are ready to go on.

## One door

**1. Why does a program ask the gateway for its feature and not for a model?**

<details>
<summary>Answer</summary>

The model can then be changed in one place in a second, without building the program again. (Lesson 8.1)

</details>

**2. Our gateway speaks the language of Amazon Bedrock. What is the advantage?**

<details>
<summary>Answer</summary>

Existing programs only need another address. No line of code changes. (Lesson 8.1)

</details>

**3. A key of the agent was found in an e-mail. What must you switch off?**

<details>
<summary>Answer</summary>

Only this one key. The other features have their own. (Lesson 8.1)

</details>

**4. Why is an answer of plan B not kept in the cache?**

<details>
<summary>Answer</summary>

Otherwise the emergency would go on after the first model is back. (Lesson 8.2)

</details>

**5. The limit per minute was never reached, but the bill is huge. Which protection was missing?**

<details>
<summary>Answer</summary>

A budget per day. A small steady stream never touches a limit per minute. (Lesson 8.2)

</details>

## New versions

**6. "Our model is 40 percent cheaper and first in all tests." What is your answer?**

<details>
<summary>Answer</summary>

"Let it take our exam first." Public tests measure other things. (Lesson 8.3)

</details>

**7. A model has 95 percent in the general exam and 68 percent in the exam of the copilot. May it go live there?**

<details>
<summary>Answer</summary>

No. The exam of the feature uses its real prompt and real questions, and it decides. (Lesson 8.3)

</details>

**8. 38 of 40 against 39 of 40. Which model is better?**

<details>
<summary>Answer</summary>

You cannot tell. One question is chance. (Lesson 8.3)

</details>

**9. Who belongs to the ten percent, and why always the same people?**

<details>
<summary>Answer</summary>

It is calculated from the person. Otherwise answers would jump between versions, and the groups could not be compared. (Lesson 8.4)

</details>

**10. What may the machine decide alone, and what not?**

<details>
<summary>Answer</summary>

It may go back at any time. Going forward is a decision of a person. (Lesson 8.4)

</details>

## Inside

**11. What must be part of the key of a cache for AI answers?**

<details>
<summary>Answer</summary>

Model, prompt, question, and the role, plus the version of the documents. (Lesson 8.5)

</details>

**12. Why is a semantic cache dangerous?**

<details>
<summary>Answer</summary>

Similar is not equal. "₹300" and "₹900" are nearly the same for a vector, and the answers are opposite. (Lesson 8.5)

</details>

**13. Where in the prompt does today's date belong?**

<details>
<summary>Answer</summary>

To the end. At the beginning it would make the saved beginning useless each time. (Lesson 8.5)

</details>

**14. 8 billion parameters at 8 bits. How large is the file, and how fast can one person read on a card with 300 GB per second?**

<details>
<summary>Answer</summary>

8 GB, and about 38 tokens per second, since the whole file is read for each token. (Lesson 8.6)

</details>

**15. "Our card does 35 tokens per second." What do you ask?**

<details>
<summary>Answer</summary>

With how many people at the same time? With continuous batching the same card does many times more. (Lesson 8.7)

</details>

## Decisions

**16. When is an own model right although it costs more?**

<details>
<summary>Answer</summary>

Data that may really not leave the house, no internet, or an own trained model. (Lesson 8.7)

</details>

**17. Up to how many vectors do you need no special index?**

<details>
<summary>Answer</summary>

About 100,000. Comparing with all takes a millisecond or two and is always right. (Lesson 8.8)

</details>

**18. Support staff get "I do not know" too often, managers do not. What is probably wrong?**

<details>
<summary>Answer</summary>

The permissions are filtered after the search, so hardly any result is left. (Lesson 8.8)

</details>

**19. Nobody released anything, but the answers got worse. What finds this out before the customers?**

<details>
<summary>Answer</summary>

The same exam each night, for all models in use. (Lesson 8.9)

</details>

**20. Why are questions and answers not in the gateway's log?**

<details>
<summary>Answer</summary>

They can hold personal data, and many people read logs. Numbers and a trace id are enough. (Lesson 8.9)

</details>

Next: [Module 9, Linux, networking and shell](../09-linux-networking-shell/README.md)
