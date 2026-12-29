![Production RAG](images/cover.jpg)

# Module 5: The New Ask

**An AI copilot for support that shows its sources and can say "I do not know"** · 4 weeks · about 40 hours · AWS cost: less than 1 USD from your credits

"The board has seen a demo," writes Daniel. "Can we have a chatbot?" The last one was switched off after nine days, because it had an answer to everything.

You do not start with a model. You start with Sofia. Then you build a copilot that finds the right rule in Meridian's policies, shows the sentence it comes from, and says honestly when there is none. You measure it with 74 questions, attack it, put it into the dashboard, and show it to the board on Thursday.

## After this module you can

- turn "we want AI" into a problem with a number, on one page
- build RAG: cut documents, search by words and by meaning, write with sources
- find the place where the copilot should say "I do not know"
- keep internal rules internal, and personal data out of the model
- build gates against attacks and against invented answers
- measure quality honestly, and see the difference between practised and new questions
- run it without a server on AWS, and say what one answer costs
- give a demo that experienced people believe

## Your plan

| Week | Read | Do |
|---|---|---|
| 1 | [5.1 The robot they asked for](lessons/01-the-robot-they-asked-for.md) · [5.2 A very well-read stranger](lessons/02-a-well-read-stranger.md) · [5.3 Where you cut](lessons/03-where-you-cut.md) | [Lab 5.1: "Can we have a chatbot?"](labs/lab-5-1-can-we-have-a-chatbot.md) |
| 2 | [5.4 Two ways to search](lessons/04-two-ways-to-search.md) · [5.5 "I do not know"](lessons/05-i-do-not-know.md) · [5.6 What the model gets to see](lessons/06-what-the-model-sees.md) | [Lab 5.2: Ask the book](labs/lab-5-2-ask-the-book.md) |
| 3 | [5.7 Trust nobody](lessons/07-trust-nobody.md) · [5.8 The exam](lessons/08-the-exam.md) · [5.9 Show it on Thursday](lessons/09-show-it-on-thursday.md) | [Lab 5.3: The exam](labs/lab-5-3-the-exam.md), [Lab 5.4: Attack it](labs/lab-5-4-attack-it.md), [Lab 5.5: On AWS](labs/lab-5-5-on-aws.md) |
| 4 | [Quiz](quiz.md) | [Project: From "we want AI" to Thursday](project/README.md) |

**No graphics card and no paid account needed.** The copilot has a brain that works offline, without any AI model. You learn everything important with it. Then you switch to a real model, on your own computer or in AWS, with one variable.

## What is in this folder

| | |
|---|---|
| [lessons/](lessons/) | Nine lessons of about eleven minutes |
| [labs/](labs/) | Five labs with every command and the result you should see |
| [project/](project/README.md) | The project of this module, the complete copilot, policies, questions and tests |
| [templates/](templates/) | PRD-lite, evaluation sheet and demo script, with a [finished example](templates/examples/prd-lite-copilot.md) |
| [quiz.md](quiz.md) | 20 questions with answers |
| [slides/](slides/) | A slide deck for teachers and for a quick look back |
| [handbook/](handbook/) | Everything as one PDF, to print or to read offline |

## What does it cost?

| Lab | AWS services | Free plan | Cost if you delete it the same day |
|---|---|---|---|
| 5.1 to 5.4 | none | | 0 |
| 5.5 | Lambda, S3, S3 Vectors, Bedrock, CloudWatch, SNS | yes, or without a model | a few cents, plus about 0.02 USD per hour for the server of Module 3 |

Next module: [Module 6, Agents and integration](../06-agents-integration/README.md)
