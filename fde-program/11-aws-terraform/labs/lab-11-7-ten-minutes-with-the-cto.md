# Lab 11.7: Ten minutes with the CTO

| | |
|---|---|
| **Time** | 2 hours |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | Excel or [LibreOffice](https://www.libreoffice.org), lesson 11.9 |
| **You learn** | To answer "what does it cost?" with a number, a decision and a calm voice |

## Step 1: Find your way

Open `project/cost/meridian-cost-model.xlsx`. Click on the number of the normal month and follow it back to its inputs. How many of them are guesses? Make a list with the name of the person whom you would ask.

## Step 2: Five questions

Change yellow cells. Write down the old and the new number, and undo it.

1. Grace says that the real average order is **1,450 rupees**. What does the sentence about the second copy of the database say now?
2. No cache in the Black Friday week. How many servers do you need?
3. Everything in Mumbai. How much more per month?
4. The copilot is a success: ten times as many AI answers. Does it matter?
5. The rupee falls to 95 for one dollar.

<details>
<summary>Answers</summary>

1. One minute without orders now costs 45 dollars instead of 207. So the second copy pays for itself at about 3 minutes per month instead of 0.6. The recommendation is still right, but the sentence is different.
2. 15 instead of 6. And the whole load lands on the database.
3. About 136 dollars, mainly because of the database.
4. Hardly: 2,000 answers per day cost about 3 dollars per month with the small model. (Module 8 shows when this changes: with a large model.)
5. The bill in rupees rises by 5.6 percent, although nothing has changed. Who carries this risk, you or the client? This belongs in the contract.

</details>

## Step 3: Check three prices

Choose the three largest items. Open the page in the column *Page to check*, and compare. Is one different? Correct it and write today's date next to it.

## Step 4: One page

Take the template [cost-conversation.md](../templates/cost-conversation.md) and fill it in: one number, three decisions, one recommendation, and what is missing. [An example](../templates/examples/cost-conversation-black-friday.md) shows how it can look.

## Step 5: The ten minutes

Somebody plays Daniel. Ten minutes, with a clock. He has this list, you do not know it:

<details>
<summary>For Daniel only</summary>

- Interrupt after 90 seconds: "The number, please."
- "My old company paid half of that."
- "Why Virginia? Our customers are in Pune."
- "Cut it by a third. Now."
- "What happens if we are ten times as successful?"
- "What are you not telling me?"
- Be silent for ten seconds after an answer. See whether they start to give discounts.

</details>

Afterwards ask: which number did you remember? If it is not the one that you wanted, change the page.

## You are finished when

- [ ] You can say the cost per order without looking
- [ ] Three prices have today's date
- [ ] Your page has a recommendation, not only a table
- [ ] You have survived the silence

## If something does not work

| What you see | What to do |
|---|---|
| All numbers are empty | Preview programs do not calculate. Open it with Excel or LibreOffice |
| You have destroyed a formula | `python cost/make_cost_model.py` makes a fresh one |

## Clean up

Nothing.

Next: the [project](../project/README.md), or the optional [lab 11.8, Kubernetes by Amazon](lab-11-8-the-eks-sprint.md)
