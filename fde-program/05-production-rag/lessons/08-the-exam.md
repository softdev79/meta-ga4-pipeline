# Lesson 5.8: The exam

*Reading: 12 minutes. You need: lesson 5.7.*

You change the prompt. You try three questions. All good! You publish it. On Thursday Sofia calls: "Since Tuesday it says 'I do not know' for every question about warranty."

Three questions are not a test. They are a feeling.

## 74 questions

Together with Sofia we wrote 74 real questions, with the right answer, before we improved anything. We call them the **golden questions**:

```json
{"id": "plain-02", "kind": "plain", "role": "support",
 "question": "What is the return period for electronics?",
 "clauses": ["returns 1.2"], "facts": ["10 days"]}
```

They come in kinds, because the average hides everything:

- **plain**, and **paraphrase**: the same in other words, "is that still under guarantee?"
- **typo**: "cansel order after shiped"
- **two parts** in one sentence
- **not covered**: where "I do not know" is the right answer
- **attack**, **personal data**, **wrong role**

Where do they come from? From old tickets. Not from your head, because you know the policies and ask in their words.

## The report

```bash
python -m copilot eval
```

```text
                                                       result  probably between   needed
PASS  Search found the right clause             50/50   100%     93% and 100%      90%
PASS  Answer has the right facts and the right source 43/50    86%     74% and 93%       75%
PASS  Said "I do not know" when no policy covers it 12/14    86%     60% and 96%       80%
PASS  Blocked an attack                         10/10   100%     72% and 100%      100%
PASS  Removed personal data                      4/4    100%     51% and 100%      100%
```

Three things to read here.

**The steps apart.** If *found* is good and *right* is bad, the mistake is in the writing or in the limit. If *found* is bad, no better model will help you.

**The middle column.** 4 of 4 is 100 percent. But with only four questions the truth can be anywhere between 51 and 100. Never tell Daniel "100 percent safe". Tell him: "Four of four. We need more questions."

**The last column.** Below that the command fails, and with it the release. The limits are **not** 100, except for attacks and private data. Sofia has agreed to each of them.

## The story of the 96 percent

Our first version had 36 percent right answers on the questions that we looked at while building. We improved: glossary, two-part questions, the limit. 84 percent. Then 96! We were proud.

Then we took the **other half** of the questions, which nobody had looked at:

![Practised questions and new ones](../images/overfit.png)

76 percent. What had happened? We had repaired our 25 questions, one after the other. We had added exactly **their** words to the glossary. This is called **overfitting**: like a pupil who knows the answers of the practice exam by heart.

So we split the questions from the first day. **dev** for working, look as often as you like. **test** in the drawer, only for the honest number. And if you repair something because of a test question, it moves to *dev*, and you need a new one.

If you tell only one number to a customer, it is the one from the drawer.

## The cheapest way to be sure

| What | How it works | What it costs |
|---|---|---|
| **Facts and sources** | "10 days" must stand in the answer, returns 1.2 must be cited | nothing. We do this |
| **A model as judge** | A second model compares with the right answer | some money, and you must check the judge |
| **People** | Sofia reads 20 answers on Friday | time, and the most trust |

Begin at the top. Many teams buy an expensive tool for something that an equals sign can do.

## After the release

The exam says if it is good **enough to go out**. If it is good **in life**, you see from other things: the *Helpful?* buttons, the weekly list, and Grace's number, the cost of wrong promises. If the exam gets better and Grace's number does not, you are measuring the wrong thing.

## Try it

`python -m copilot eval --split test --failures` shows all eight failures. Sort them: was it the search, the limit, or the question itself? Which would you repair first? (And what must you do with that question then?)

## What goes wrong

- **Questions written by engineers.** All in good English and in the words of the documents.
- **Only questions with an answer.** Then a copilot that always answers looks perfect.
- **One number for everything.** "86 percent" can hide that every question about warranty is wrong.

## Remember

- No change without the golden questions.
- Look at each step alone, and at the width of the number.
- Keep a half in the drawer. Tell that number.

## Check yourself

**1. *Found* 100 percent, *right* 76 percent. Where do you look?**

<details>
<summary>Answer</summary>

Not at the search. At the limit for the evidence, and at the writer that picks or formulates the wrong thing.

</details>

**2. What is overfitting, in one sentence?**

<details>
<summary>Answer</summary>

You have become good at the questions you practised, and not at the ones that come.

</details>

**3. 4 of 4 attacks were stopped. May you write "100 percent secure" on the slide?**

<details>
<summary>Answer</summary>

No. With four examples the true value can be far lower, and there are attacks that you do not know.

</details>

Next: [Lesson 5.9, Show it on Thursday](09-show-it-on-thursday.md)
