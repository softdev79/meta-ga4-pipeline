# Lesson 8.6: Inside the machine

*Reading: 11 minutes. You need: no mathematics, only multiplication.*

"Why don't we run our own model?" asks Harish. "We have servers." Good question. To answer it, you must know what such a model does all day. Three numbers are enough.

## Number one: how large is it?

A model with 8 billion parameters is a file with 8 billion numbers. Each takes 2 bytes. 16 gigabytes. That is all.

It must be completely in the memory of the graphics card, since it is read completely for each word. Graphics card, because it can read its memory ten times faster than a normal computer.

Too large? You round the numbers: 1 byte instead of 2, or half a byte. This is **quantization**. Like a photo with fewer colours: up to a point nobody notices it. 16 GB become 8 or 4. Our exam tells you if you went too far.

## Number two: how fast does it write?

A model writes one piece of a word after the other, a **token**. For **each** token it reads the whole file once. The card in our example reads 300 GB per second:

```text
300 GB per second / 16 GB = 19 tokens per second
300 GB per second /  4 GB = 75 tokens per second
```

A person reads about 5 tokens per second. So both are fast enough for **one** person. But you do not have one.

Notice that not the clever part is the bottleneck, but the carrying. As in Arjun's warehouse: people pack quickly, and they wait for the shelf.

## Number three: how much does it remember?

During a conversation the model keeps notes for each token that it has read. This is the **KV cache**. For our 8 billion model: 128 kilobytes per token.

```text
a chat with 8,000 tokens x 128 KB = 1 GB
```

One gigabyte. For **one** person. Now the table:

```text
model                 model GB  KB per token  with 1,000 tokens  8,000  32,000  tokens/s for one
8 billion, 16 bit         16.0           128                 42      5       1                19
8 billion, 8 bit           8.0           128                103     12       3                38
8 billion, 4 bit           4.0           128                134     16       4                75
70 billion, 16 bit       141.2           320                  -      -       -                 -
```

![How many conversations fit into one card?](../images/memory.png)

A card with 24 GB, and the middle columns say how many conversations fit at the same time. With short ones 134, with long ones four. This is the answer to a riddle from daily life: **long contexts are expensive not only because of reading, but because they take the seats of others.**

So when somebody says "Just put all documents into the prompt, the model can take a million tokens", you now know what it costs. Good search (Module 5) is not old-fashioned. It is what makes the thing affordable.

And the model with 70 billion parameters? It does not fit at all, not even at 4 bit. You need several cards that work together.

## Two times, not one

A person who waits notices two different things:

- **Time to the first word.** During it the model reads the question. Long prompt, long wait.
- **Speed of writing.** From then on, word after word.

That is why chats write while they think. You see something after half a second, and the rest you read along. The whole answer takes just as long, but it feels different. So measure both separately, and look at the slowest one percent.

## What do you do with it?

You will probably never build such a machine. But these three numbers answer questions that come every week:

| Question | Answer |
|---|---|
| "Will this model run on our server with 24 GB?" | parameters x bytes, plus the notes. 8 billion yes, 70 billion no |
| "Why is it slow with 50 pages of text?" | reading, and fewer people fit at once |
| "Why does a small model help so much?" | half the size is twice the speed **and** more seats |

## Try it

```bash
python -m serving memory
```

A model has 14 billion parameters. How large is it with 8 bits? How many tokens per second does one person get on our card? (14 GB, and 300 / 14 = about 21.)

## What goes wrong

- **Only the model was counted.** It loads, and with the third user the memory is full.
- **"It answers in 2 seconds."** With one user. Ask for 20.
- **A larger context as a solution for bad search.** You pay for it with each question.

## Remember

- Parameters times bytes is the size. It must fit into the card.
- For each token the whole model is read. Reading speed divided by size is the speed.
- Each conversation takes memory. Long ones take the seats of others.

## Check yourself

**1. 3 billion parameters at 16 bits. How large?**

<details>
<summary>Answer</summary>

About 6 GB: 3 billion times 2 bytes.

</details>

**2. Why does a model at 4 bits write four times as fast as at 16 bits?**

<details>
<summary>Answer</summary>

For each token the whole model is read from memory, and it is only a quarter as large.

</details>

**3. The conversations get four times as long. What happens to the number of people per card?**

<details>
<summary>Answer</summary>

About a quarter. The notes grow with each token.

</details>

Next: [Lesson 8.7, Rent or own?](07-rent-or-own.md)
