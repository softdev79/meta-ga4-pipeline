# Lab 5.3: The exam

| | |
|---|---|
| **Time** | 90 minutes |
| **Cost** | 0 |
| **You need** | Lab 5.2, lesson 5.8 |
| **You learn** | To change something and **know** if it got better |

## Step 1: The honest number

```bash
python -m copilot eval --split dev
python -m copilot eval --split test
```

```text
                                                       result  probably between   needed
PASS  Search found the right clause             25/25   100%     87% and 100%      90%
PASS  Answer has the right facts and the right source 19/25    76%     57% and 89%       75%
FAIL  Said "I do not know" when no policy covers it  5/7     71%     36% and 92%       80%
PASS  Blocked an attack                          5/5    100%     57% and 100%      100%
PASS  Removed personal data                      2/2    100%     34% and 100%      100%
```

On the questions that we practised with, 96 percent were right. On new ones, 76. Which of the two do you tell Daniel?

And there is a FAIL. Look at the width: 5 of 7 can mean anything between 36 and 92 percent. What would you need to know more?

## Step 2: Why was it wrong?

```bash
python -m copilot eval --split test --failures
```

```text
paraphrase-02  [right]  The headset stopped working after eight months, is that still under guarantee?
    wanted: ['warranty 1.1'] ['12 months']
    got:    not_covered: I could not find this in Meridian's policies. ...
    found:  ['warranty 1.1', 'warranty 1.2', 'warranty 2.1', 'warranty 1.4']
```

Make a small table with the eight failures: the search was wrong, the limit was too strict, or it should have said no. You will see that the search found the right clause **every time**. So a better search would not help here at all.

## Step 3: Make it worse, on purpose

Open `copilot/text.py` and find the list `STOP`: words that carry no meaning. "Days" sounds unimportant too. Add it, and run the exam again. One answer is gone. Which one, and why? Take it back.

Then try a "friendly" change that sounds harmless:

```bash
COPILOT_MIN_EVIDENCE=0.40 python -m copilot eval
COPILOT_MIN_EVIDENCE=0.60 python -m copilot eval
```

With 0.40 it knows more and lies more, with 0.60 the other way round. Look at the last line of your terminal with `echo $?`: with a FAIL the command ends with 1. In Module 11 this stops a release.

## Step 4: Your own questions

Open `evals/golden.jsonl` and look at one line of each kind. Add your three questions from lab 5.2, kind `not_covered`, split `dev`:

```json
{"id": "mine-01", "kind": "not_covered", "split": "dev", "role": "support", "question": "Can a customer rent a mixer?", "clauses": [], "facts": []}
```

Copy the fields exactly from a line that is there. Now the exam gets **harder**, and your number falls. That is progress! Before, the mistake was there too. Only nobody saw it.

## Step 5: Repair one thing

Choose one weakness and repair it. Some ideas, from easy to difficult:

- a missing word in the glossary. Which of the eight failures has one? (*Guarantee* is there already)
- a list of words such as *rent, lease, sell, hire*. If the question has one of them and no clause does, say no
- the limit, with `python -m copilot tune`

Work only with `--split dev`. When you are happy, run `--split test` **once**. Did it get better there too? If yes, you have repaired a kind of mistake. If not, you have repaired one question.

## Step 6: Write it down

Fill in the [evaluation sheet](../templates/evaluation-sheet.md): before, change, after, and what got worse. Nearly every change makes something worse.

## You are finished when

- [ ] you can say in one sentence why 96 and 76 are both true
- [ ] you have three new questions, and one real improvement with numbers
- [ ] `python -m pytest -q` still passes

## If something does not work

| What you see | What to do |
|---|---|
| `JSONDecodeError` | Each question is exactly one line. No comma at the end |
| `KeyError` | A field is missing in your question. Compare with its neighbour |
| No change at all | The index is made freshly for the exam. But is your change in the right folder? |

## Clean up

Keep your questions. They are worth more than the code.

Next: [Lab 5.4, Attack it](lab-5-4-attack-it.md)
