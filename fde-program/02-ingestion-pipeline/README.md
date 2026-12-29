![The Ingestion Pipeline](images/cover.jpg)

# Module 2: The Ingestion Pipeline

**Python that works at night, when nobody is watching** · 5 weeks · about 45 hours · AWS cost: 0

On Tuesday, Arjun's people packed forty orders that were already cancelled. The list was from Sunday. In that night a script had met the date 31 February, had stopped, and had told nobody.

You build the program that replaces it. It reads the old database in small pieces, checks every record, parks the broken ones with a reason, and loads the rest. You can pull the plug at any moment and start it again. And when it does not run at all, somebody gets a message.

## After this module you can

- build a Python service that others can install, run and repair
- read millions of rows with the memory of a small machine
- turn messy texts into clean values without ever guessing
- write a job that survives crashes, restarts and a bad network
- test the mistakes and not only the sunny day, with pytest
- hand over files that prove that they are complete

## Your plan

| Week | Read | Do |
|---|---|---|
| 1 | [2.1 The job that runs while you sleep](lessons/01-the-job-that-runs-while-you-sleep.md) · [2.2 A project that others can run](lessons/02-a-project-that-others-can-run.md) | [Lab 2.1: The first night](labs/lab-2-1-the-first-night.md) |
| 2 | [2.3 Read a little, then forget it](lessons/03-read-a-little-then-forget-it.md) · [2.4 Never guess](lessons/04-never-guess.md) · [2.5 A place for bad records](lessons/05-a-place-for-bad-records.md) | Read `sources.py`, `normalise.py` and `models.py` in the [project](project/) |
| 3 | [2.6 Pull the plug](lessons/06-pull-the-plug.md) · [2.7 When the network says no](lessons/07-when-the-network-says-no.md) | [Lab 2.2: Pull the plug](labs/lab-2-2-pull-the-plug.md) |
| 4 | [2.8 Tests that find real mistakes](lessons/08-tests-that-find-real-mistakes.md) · [2.9 The file that proves itself](lessons/09-the-file-that-proves-itself.md) | [Lab 2.3: The new scanner](labs/lab-2-3-the-new-scanner.md) · [Lab 2.4: A file that proves itself](labs/lab-2-4-a-file-that-proves-itself.md) on AWS |
| 5 | [Quiz](quiz.md) | [Project: The night service](project/README.md) |

You need the old database from [Module 1](../01-fde-launchpad/README.md). One command builds it, the first lab shows how.

## What is in this folder

| | |
|---|---|
| [lessons/](lessons/) | Nine lessons of about twelve minutes |
| [labs/](labs/) | Four labs with every command and the result you should see |
| [project/](project/README.md) | The project of this module, with a rubric, all the code and 72 tests |
| [templates/](templates/) | Data contract and runbook, with [finished examples](templates/examples/) |
| [quiz.md](quiz.md) | 20 questions with answers |
| [slides/](slides/) | A slide deck for teachers and for a quick look back |
| [handbook/](handbook/) | Everything as one PDF, to print or to read offline |

## What does it cost?

| Lab | AWS services | Free plan | Cost if you delete it the same day |
|---|---|---|---|
| 2.1, 2.2, 2.3 | none | | 0 |
| 2.4 | S3, Lambda, SNS, EventBridge Scheduler | yes | 0 USD, everything is inside the free amounts |

Next module: [Module 3, The Platform Backend](../03-platform-backend/README.md)
