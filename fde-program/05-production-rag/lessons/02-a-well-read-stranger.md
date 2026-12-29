# Lesson 5.2: A very well-read stranger

*Reading: 11 minutes. You need: lesson 5.1.*

You ask a famous AI model: "How long can a customer of Meridian return headphones?"

It answers, friendly and fluent: "At Meridian, you can usually return headphones within 30 days."

It is 10 days. The model has never seen Meridian's rules. But it has read thousands of return policies, and "30 days" is what usually stands there.

## What the machine does

A **large language model** (LLM) has read a very large part of the internet, and it has learned one thing: which piece of text comes next. The pieces are called **tokens**, about three quarters of a word each. It does not look anything up. It has no list of facts. It continues a text so that it sounds right.

Most of the time the text that sounds right **is** right. And sometimes it is wrong in the same friendly voice. That is called a **hallucination**, and it is not a bug that will be repaired next month. It is how the machine works.

Think of a very well-read stranger. They can write, summarise and explain. They have never been inside your company.

## Open book

How do you ask a stranger about your rules? You give them the page:

![Ask the search first, then the model](../images/rag.png)

1. **Search** the right clauses in our own documents.
2. **Give** them to the model, together with the question.
3. The model writes an answer **only from them**, and says where it stands.

This is **retrieval-augmented generation**, RAG. An exam with an open book instead of from memory.

It has beautiful results: a rule changes, you change a document, and the next answer is right. Every answer can show its source. And who may not read a document does not get an answer from it.

## The other ways, and when they fit

| Way | When it is right |
|---|---|
| **Everything into the question** | Our 80 clauses would even fit. But you pay for all of them with each question, and you lose the check of rights. For three pages it is perfect |
| **Search only, no model** | More often enough than people think. Our offline version does exactly this |
| **Fine-tuning** (training the model further) | Teaches style and form, not facts. Tomorrow's rule is not in it |
| **RAG** | Many documents that change, answers with a source |

## A copilot without a model

Now a surprise. The copilot in this module runs **without any AI model** at first. It searches, and then it copies the best clause word for word:

```bash
python -m copilot ask "Can sneakers be returned after 20 days?"
```

```text
Clothing and shoes can be returned within 30 days after delivery.
  source: Returns policy, 1.1
```

Why? Three reasons. You need no account and no graphics card. Every test gives the same result each time. And you see how much of a "smart AI" is good search: **most of it.** Later you switch on a real model with one variable, and everything around it stays the same.

```bash
export COPILOT_BRAIN=ollama      # a small model on your own computer
export COPILOT_BRAIN=bedrock     # a model in your AWS account
```

## What the words cost

You pay for tokens, those you send and those you get back. With the small model *Amazon Nova Micro* one of our answers needs about 450 tokens in and 80 out:

```text
450 × 0.035 / 1,000,000  +  80 × 0.14 / 1,000,000  =  0.000027 USD
```

A quarter of a paisa. Remember this number when somebody says that AI is expensive. And remember that a large model costs a hundred times more, and that a loop can ask a million times in one night.

## Try it

Ask any chatbot that you have for the return rules of a small shop in your town. How sure does it sound? Then paste the real rules in front of the question.

## What goes wrong

- **"The model knows our business now."** It knows nothing between two questions. What you do not send does not exist.
- **The biggest model first.** Begin small and measure. Change only if the numbers say so.
- **"It gives sources, so it is true."** Models invent sources too. We check them (lesson 5.7).

## Remember

- A model writes what sounds right. It does not look things up.
- RAG is the open book: search, give, write only from that.
- Most of the quality comes from the search.

## Check yourself

**1. What is a hallucination, and can you switch it off?**

<details>
<summary>Answer</summary>

A wrong statement that sounds right. You cannot switch it off, but you can make it rare with an open book, and catch many of them with checks.

</details>

**2. The return period changes tomorrow from 10 to 14 days. What do you do with RAG, and what with a fine-tuned model?**

<details>
<summary>Answer</summary>

RAG: change the document and read it in again, a minute. Fine-tuned: train again, and the old number may still come up.

</details>

**3. When would you use no model at all?**

<details>
<summary>Answer</summary>

When people only need to find the right paragraph, or when every word must be exactly as written, for example with legal texts.

</details>

Next: [Lesson 5.3, Where you cut](03-where-you-cut.md)
