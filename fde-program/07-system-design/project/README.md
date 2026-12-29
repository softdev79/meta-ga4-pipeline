# Project 7: Thursday, 15:00

*Priya, Daniel, Harish and Grace. 30 minutes. They have read your document. Or not.*

This is the most formal project of the program. You write a **design document** for Black Friday, prove it with a rehearsal, and **defend it** in front of people who ask uncomfortable questions.

Our [example](../templates/examples/design-doc-black-friday.md) shows the form. Yours must be better, because it has one part that ours leaves open: **the payment partner**.

> E-mail from PaySwift, your payment partner: *"We confirm that we can process at most 20 payments per second for you on 26 November. An extension is not possible. Kind regards."*

You expect 35 per second in the busiest minute. And customers who pay cannot come from a cache.

## What you hand in

```text
black-friday/
  design-doc.md            at most 5 pages, from the template
  envelope.md              all numbers with their source. At least one is wrong by a factor. Find it
  decisions/
    0001-....md            three ADRs, one of them says "we do NOT do ..."
    0002-....md
    0003-....md
  rehearsal/               your own steps, the result, and what it does not show
  what-we-drop.md          the list for 20:00, signed by "Priya"
  slides.pdf               at most 5
  defence.md               the questions you got, your answers, and what you changed
```

## The steps

**1. Questions first.** Write ten questions to the four people. Then open their answers.

<details>
<summary>What they say</summary>

- *Priya:* "50 times is the forecast of marketing. They took the page views of the television evening and multiplied. Last year they said 20, it was 11."
- *Priya:* "If somebody pays and hears after an hour that it did not work, we lose this customer for ever."
- *Daniel:* "I do not want a system that only one of you understands."
- *Harish:* "My team are three people. On Black Friday two of them are at a wedding."
- *Harish:* "The 20,000 orders per day? That is with the stores. Online it is about 12,000."
- *Grace:* "Cash on delivery is 58 percent, by the way. For those you do not need the payment partner."
- *Grace:* "What does it cost in the 51 other weeks?"

</details>

**2. The envelope again.** Two of these answers change your numbers a lot. Does the limit of PaySwift still hurt? In which minute?

**3. Two designs.** One simple, one ambitious. Both seriously, with cost and with what they cannot do. Then recommend one.

**4. The payment.** What does a customer see when number 21 wants to pay in the same second? There are at least three good answers. Draw yours as a sequence.

**5. Prove it.** Give the pretend backend in `rehearsal/backend.py` a payment that allows only 2 per second (a tenth). Add your protection to the shop. Show it in the table. And break something during the test.

**6. Let others read it.** Send it to two people two days before. Use the [review checklist](../templates/review-checklist.md). Write down each remark and what you did with it.

**7. Defend it.** 10 minutes for you, 20 minutes of questions. Four people with four roles. Give them the [question bank](../templates/defence-questions.md), and let each choose five without telling you. Nobody there? Use the FDE Lab, or answer them aloud with a recorder.

**8. Afterwards.** What was decided, by whom, until when? Ten lines, on the same day.

## How your work is judged

0 = missing, 1 = there, 2 = good. **12 of 16** is a good result, **14** is ready for an interview.

| Criterion | 2 points means |
|---|---|
| The envelope | Each number has a source, and you found what was wrong |
| What it must do | "How old may it be?" is answered for each kind of data |
| The design | One picture that a stranger understands. No box without a reason |
| Alternatives | A real second design, not a straw man |
| Payment | More than 20 per second do not lose anybody, and the customer knows what is going on |
| The proof | A rehearsal with an outage, and an honest paragraph about its limits |
| Decisions | Three ADRs with a price and with "when we would decide differently" |
| The defence | Calm, short, with an "I do not know yet" at the right place |

## If you want more

- **The bill.** Look at the cost model of [Module 11](../../11-aws-terraform/README.md) and put real prices behind your design.
- **Defend the other one.** Take your second design and defend it as if it were yours. What do you learn?
- **Classics.** Design in 45 minutes each, only paper: a link shortener, a taxi app, a news feed. Always in this order: questions, envelope, picture, weak points.

## What is in this folder

| | |
|---|---|
| `scale/` | Eight small simulations. Each file can be read in five minutes |
| `rehearsal/shop.py` | The shop with five protections, each with a switch |
| `rehearsal/backend.py`, `crowd.py`, `run.py` | The backend that is too slow, the crowd, and the stage manager |
| `burst.py`, `aws/burst.yaml` | The wave of orders on AWS |
| `tests/` | 19 tests |

```bash
pip install -r requirements.txt
python -m scale estimate          # also: balancer cache ring limiter retries backlog shards
python -m rehearsal.run           # about a minute. --step 3 for one step
python -m pytest -q
```

Next: [the quiz](../quiz.md), then [Module 8](../../08-enterprise-ai-architecture/README.md).
