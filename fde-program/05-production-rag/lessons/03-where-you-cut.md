# Lesson 5.3: Where you cut

*Reading: 11 minutes. You need: lesson 5.2.*

A document goes into the machine like a carrot into a kitchen: in pieces. These pieces are called **chunks**. How you cut decides what can be found later. No model can repair a bad cut.

## Three knives

Here is a part of the real policy:

```text
## 1. How long customers have
**1.1** Clothing and shoes can be returned within 30 days after delivery.
**1.2** Electronics can be returned within 10 days after delivery.
```

- **Every 40 words**, as many tutorials do. The cut goes through the middle of a rule. One piece ends with "Electronics can be returned within", the next begins with "10 days".
- **By section.** All rules of chapter 1 together. The model gets the shoes too when somebody asks about headphones.
- **By clause.** One rule, one piece. That is what we do, because here a rule is exactly one numbered sentence.

Do not believe me. Measure it, `python -m copilot compare`:

```text
cut by    search       found   right  honest
clause    hybrid        100%     96%    100%
section   hybrid        100%     92%     86%
words     hybrid         96%     92%     86%
```

*Honest* is the interesting column: how often it says "I do not know" when it should. With big, mixed pieces there is always **some** word that fits, and so it answers questions that it should leave alone.

These numbers belong to **our** documents. In a novel or a long contract another knife is the right one. The lesson is not "cut by clause". It is "cut where the meaning ends, and measure".

## A piece needs its name

"Electronics can be returned within 10 days after delivery." If the piece is alone, search does not know that this is the returns policy. So we put title and heading in front:

```python
return f"{self.title}. {self.heading}. {self.text}"
# Returns policy. How long customers have. Electronics can be returned within 10 days ...
```

One line of code, and one of the best ones in the project.

## A document has a passport

At the top of each file there is a block:

```text
---
id: returns
status: active
effective: 2026-04-01
owner: Sofia Khan
audience: ops, support, manager, service
---
```

- **status.** On the drive lies also the policy of 2023: "7 days for everything". If it gets into the index, the copilot gives the wrong answer with a real source. This is worse than a hallucination. We read only `active`.
- **audience.** Who may see it. More in lesson 5.6.
- **owner.** Whom we ask when something is missing. A document without an owner is already old.

If the block is missing, reading stops with an error. A half document is not better than none.

## Fingerprint of the knowledge

```text
Indexed 80 chunks from 11 documents. Version 4bf1d7e8888a
```

The version is calculated from the text. Change one word, and it is another one. We store it with every answer. In March, when Grace asks "Why did it say 10 days in December?", you can answer.

## Real documents are not that nice

Ours are clean text files. In the wild you get PDF scans, Excel tables, screenshots, and three versions of the same rule with the name `FINAL_v2_new`. In most projects **half of the time** goes into that. Three pieces of advice:

1. Do not start with 4,000 documents. Take the ten that answer most questions.
2. Let somebody from the department say which version is valid. You cannot know.
3. A table becomes one sentence per row: "Pressure cookers have a warranty of 5 years."

## Try it

Copy the folder `policies`, open `returns-2023.md`, and change `superseded` to `active`. Read it in again and ask with `--explain` about shoes. On which place does the old rule appear? Which model would notice that it is old? Change it back.

## What goes wrong

- **"We throw the whole SharePoint in."** Then you have a search machine for old mistakes.
- **Tables are cut into words.** "5 years" stands alone, and nobody knows of what.
- **The same text twice.** The first four places are taken by copies, and the right rule is number five.

## Remember

- Cut where the meaning ends. Then measure.
- Put title and heading into each piece.
- Only valid documents, with an owner and with readers.

## Check yourself

**1. Why is an old policy in the index worse than a hallucination?**

<details>
<summary>Answer</summary>

It comes with a real source, so everybody believes it, and all our checks find nothing wrong.

</details>

**2. Why does the *section* knife make the copilot less honest?**

<details>
<summary>Answer</summary>

Big pieces hold many words. Some of them fit to nearly every question, so it looks as if there was an answer.

</details>

**3. What is the version of the index good for?**

<details>
<summary>Answer</summary>

To explain an old answer: we can see exactly which texts the copilot knew on that day.

</details>

Next: [Lesson 5.4, Two ways to search](04-two-ways-to-search.md)
