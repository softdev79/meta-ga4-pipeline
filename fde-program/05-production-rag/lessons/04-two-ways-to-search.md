# Lesson 5.4: Two ways to search

*Reading: 12 minutes. You need: lesson 5.3.*

A customer writes: "Can I send my sneakers back?" In the policy stands: "Shoes can be **returned**." Not one important word is the same.

Another writes: "MR-KIT-0058, the lid is broken." Here only one thing counts, the exact number.

You need two different kinds of search. This lesson builds both.

## Search 1: the same words

**Keyword search** counts shared words. The best known formula is called **BM25**, and it has three ideas that you can understand without mathematics:

- **Rare words count more.** "Bedsheet" says a lot. "Item" stands everywhere.
- **The second time counts less.** A text with "return" ten times is not ten times better.
- **Long texts get a small minus.** They hold many words by accident.

Before counting we cut the endings off, so that *return, returned* and *returning* are the same word.

It is fast and exact, and it needs no model. And it does not know that sneakers are shoes.

## Search 2: the same meaning

An **embedding model** turns a text into a list of numbers, for example 512 of them. Texts with a similar meaning get similar lists. Imagine a map: *sneaker* lies next to *shoe*, and far away from *pressure cooker*. Then searching is easy: **who lives nearby?**

![Words on a map of meanings](../images/map.png)

Such a list is a **vector**, so this is called vector search. "Near" is measured as an angle, the *cosine*: 1 means the same direction, 0 means unrelated.

It finds "send back" for "return", also in other languages if the model has learned them. But for `MR-KIT-0058` it finds happily `MR-KIT-0085`. Nearly the same!

> [!NOTE]
> Our offline embedding is not a trained model. It compares pieces of words, three letters each. So it forgives "retrun", but it does not know that a sneaker is a shoe. With `ollama` or `bedrock` you get a real one.

## Together

How do you put two lists together? The points are not comparable, 14.2 here and 0.83 there. But the **places** are:

```python
for ranking in rankings:
    for position, item in enumerate(ranking, start=1):
        score[item] += 1 / (60 + position)
```

Who is high in both lists wins. This is **reciprocal rank fusion**, four lines, and it is nearly impossible to beat it with more clever things. Both searches together are called **hybrid search**.

```text
cut by    search       found   right  honest
clause    keyword        96%     96%    100%
clause    vector         88%     88%    100%
clause    hybrid        100%     96%    100%
```

## The language of the house

At Meridian nobody says "Meridian credit". They say "wallet". Customers say "earphones", and the policy says "electronics". No model from outside can know all this. Sofia's team can. They wrote a list of 61 pairs:

```json
"earphones": "electronics headphones",
"send back": "return",
"wallet": "meridian credit"
```

What is this small list worth?

```text
clause    hybrid        100%     96%    100%
clause    hybrid         88%     76%    100%   without the glossary
```

Twenty percentage points of right answers. From an afternoon with Sofia and no line of code. **This is typical for our work.** The best improvement often sits in the next room and drinks tea.

## Questions with two parts

"How long, and who pays?" is one sentence with two topics. One search finds the middle of both, which is nothing. So we split at "and who", "and how", and search twice.

## Try it

```bash
python -m copilot ask "How long can a customer return headphones?" --explain
```

It says that it does not know! Look at the list below: the right clause stands on place one, but the evidence is only 0.27. The word *earphones* is in the glossary, *headphones* is not. Add it, and ask again. That is step 4 of lab 5.2.

## What goes wrong

- **Only vectors, because it is modern.** Then numbers, names and codes are found badly.
- **Two models.** Texts were turned into numbers with model A, the question with model B. The numbers do not fit together. Our index remembers the model and refuses.
- **More pieces to be safe.** 20 pieces instead of 4: more cost, more noise, and the model misses the right one in the middle.

## Remember

- Words find codes and names. Meaning finds other words. Use both.
- Put lists together by places, not by points.
- The language of the house is worth more than a better model.

## Check yourself

**1. Which search finds "error E-4711", and which finds "my parcel is still not here"?**

<details>
<summary>Answer</summary>

The error code: keyword search. The parcel: vector search, because in the policy stands perhaps "late delivery".

</details>

**2. Why do we not simply add the points of both searches?**

<details>
<summary>Answer</summary>

They are on different scales. 14 and 0.8 cannot be added in a meaningful way. Places can be compared.

</details>

**3. What brought 20 percentage points in our case?**

<details>
<summary>Answer</summary>

A glossary with 61 pairs that the support team wrote.

</details>

Next: [Lesson 5.5, I do not know](05-i-do-not-know.md)
