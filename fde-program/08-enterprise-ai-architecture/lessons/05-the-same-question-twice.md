# Lesson 8.5: The same question twice

*Reading: 9 minutes. You need: lesson 7.3 and lesson 8.1.*

Every morning at nine, forty people ask: "What does shipping cost?" Forty times a machine thinks about it, forty times you pay.

You know the medicine from Module 7, a cache. With AI it is even more useful, because an answer takes a second and costs money. And it is more dangerous. Let us look at both.

## Exactly the same

The simple kind: same model, same prompt, same question → same answer from the memory.

```text
copilot    mini-1         191 answers    75% from the cache    32 ms
```

In our practice traffic three of four answers cost nothing. In real life it will be less, as people write differently. For a button such as "Explain this order status" it is close to 100 percent, for a free chat maybe 5.

Three rules make it safe:

1. **The name of the model is part of the key.** After a change nobody gets an answer of the old model. Rolled back? The old answers are there again.
2. **Everything that changes the answer is part of the key.** Prompt, documents, and the *role*. Kavya and a manager may ask the same question and must not see the same thing.
3. **Nothing with tools.** "Where is my order?" was true five minutes ago.

## Nearly the same

Now somebody has a clever idea: "'How long can I return shoes?' and 'How many days do I have to return shoes?' are the same question. Let us compare the *meaning*!"

You know how: turn both into vectors, and if they are close enough, take the old answer. This is called a **semantic cache**, and there are products for it. We measured it: 30 pairs that mean the same, and 30 that only look like it.

```text
similar enough from   saved calls   wrong answers
0.95                    0 of 30           0 of 30
0.90                    0 of 30           6 of 30
0.80                    1 of 30          19 of 30
0.60                   13 of 30          29 of 30
```

![A dangerous kind of saving](../images/semantic.png)

Read the line 0.80: one call saved, 19 customers with a wrong answer. And this is the most dangerous pair:

```text
similarity 0.94:
  What does shipping cost for ₹300?
  What does shipping cost for ₹900?
```

₹49 or free. For a vector these are nearly the same sentence. **The one word that changes everything is small.** 300 and 900, "with" and "without", "can" and "cannot".

To be fair: our pretend vectors look at words more than at meaning. Good real ones do better, and you can test it with `cache-lab --embed ollama`. But the principle stays: *similar* is not *equal*. Before somebody uses one, let them do this test with your own pairs, and count the wrong answers, not the saved ones.

When does it work? If a person looks at it: "Similar questions that were already answered." Then it is a suggestion, and the danger is gone.

## Keep the beginning

There is a third kind, and it is the best one. It sits in the model itself.

Each question to the copilot begins with the same long text: rules, examples, tools, perhaps 2,000 words. Then come 20 words from the customer. The model reads the beginning again each time. With **prompt caching** it keeps its notes about the beginning and only reads the new part.

The answer is still made fresh, so it cannot be wrong or old because of it. It is cheaper and the first word comes faster. In the next lesson but one we measure it on our own machine.

It only works if the beginning is **exactly** the same. So order your prompt like this:

```text
1. what never changes      rules, tools, examples
2. what changes rarely     documents
3. what always changes     date, name, question
```

One "Today is Tuesday, 09:14" in the first line, and nothing is ever reused. This is the most common and most expensive small mistake in AI programs.

## Try it

Take the prompt of your copilot (`05-production-rag/project/copilot/`). Where is the first thing that changes with each call? How much comes after it that would always be the same?

## What goes wrong

- **The role is not in the key.** A customer sees what was written for a manager.
- **The document changed, the answer did not.** Put the version of the index into the key.
- **"90 percent hit rate!"** And how many of them are right? A cache that answers a lot and wrong is worse than none.

## Remember

- Exactly the same question: safe, if model, prompt and role are in the key.
- Nearly the same question: dangerous. Test it with your own pairs.
- What never changes goes to the beginning of the prompt.

## Check yourself

**1. Why is the name of the model part of the key?**

<details>
<summary>Answer</summary>

Otherwise after a rollout people would still get answers of the old model, and you would compare the wrong things.

</details>

**2. "₹300" and "₹900" have a similarity of 0.94. What does this tell you?**

<details>
<summary>Answer</summary>

Similarity does not mean the same answer. A small word or a number can change everything.

</details>

**3. Why can prompt caching not give an old answer?**

<details>
<summary>Answer</summary>

It only saves the reading of the beginning. The answer itself is made fresh each time.

</details>

Next: [Lesson 8.6, Inside the machine](06-inside-the-machine.md)
