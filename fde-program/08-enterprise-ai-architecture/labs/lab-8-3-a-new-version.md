# Lab 8.3: A new version

| | |
|---|---|
| **Time** | 90 minutes |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | Lab 8.1, lessons 8.3 to 8.5 and 8.9 |
| **You learn** | Exam, ten percent, everybody, and back. And what goes wrong at night |

## Step 1: The door is closed

```bash
python -m gateway canary copilot mini-2 10
```

```text
Not possible: mini-2 has no exam result yet. Run: python -m gateway eval mini-2
```

So, three candidates and the one in use take the exam:

```bash
python -m gateway eval mini-1
python -m gateway eval mini-2
python -m gateway eval mini-3
python -m gateway eval large-1
```

```text
mini-1: 95% right. Wrong answers by kind: {'case': 1, 'honest': 1}
mini-2: 100% right. Wrong answers by kind: none
mini-3: 78% right. Wrong answers by kind: {'lookup': 2, 'case': 4, 'numbers': 1, 'honest': 2}
large-1: 98% right. Wrong answers by kind: {'honest': 1}
```

Try to use mini-3 all the same. What does the gateway say?

## Step 2: Ten percent

```bash
python -m gateway canary copilot mini-2 10
python -m gateway traffic
python -m gateway report
```

How many answers came from mini-2? Is it really ten percent? Why not exactly? (Tip: ten percent of the *people*, and not all of them ask equally often.)

## Step 3: Three o'clock in the morning

```bash
python -m gateway canary copilot mini-2 50
python -m gateway traffic --break mini-2 --seconds 12 --feature copilot
python -m gateway status
```

```text
  event: automatic_rollback copilot mini-2 3 of the last calls failed
  156 cached, 61 answered, 35 ThrottlingException, 3 rescued by plan B
```

No candidate any more, and nobody was at the computer. Find the rule in `gateway/core.py` (`_watch_canary`). From how many failures on does it act? What would happen if you removed the "at least 20 calls"?

## Step 4: Everybody, and back

```bash
python -m gateway canary copilot mini-2 10
python -m gateway promote copilot
python -m gateway rollback copilot
```

Time it: how long does the way back take?

## Step 5: Nobody changed anything

```bash
python -m gateway watch
PRETEND_DRIFT=mini-1 python -m gateway watch
```

```text
ok     large-1    exam before: 98%, tonight: 98%
ALARM  mini-1     exam before: 95%, tonight: 80%
```

The variable makes the pretend provider worse behind the same name. It is 07:00, and you see this line. What are your first three actions, and in which order?

<details>
<summary>Our answer</summary>

1. Look at *which* questions are wrong now (`python -m gateway eval mini-1`), and whether customers feel it: thumbs down. 2. If yes: change to a model that passed the exam. It is one word. 3. Tell the owner, and ask the provider. Not: change the prompt in a hurry. You do not know yet what the problem is.

</details>

## Step 6: A tempting saving

```bash
python -m gateway cache-lab
```

```text
similar enough from   saved calls   wrong answers
0.90                    0 of 30           6 of 30
0.80                    1 of 30          19 of 30

The most dangerous pair, similarity 0.94:
  What does shipping cost for ₹300?
  What does shipping cost for ₹900?
```

Add three pairs to `evals/pairs.jsonl` that look alike and must have different answers. Can you find a more dangerous one? With Ollama and `ollama pull nomic-embed-text` you can test real vectors: `python -m gateway cache-lab --embed ollama`.

## You are finished when

- [ ] a model without an exam, and one with bad marks, were refused
- [ ] a rollback happened without you
- [ ] you know what you do at 07:00 when the exam fell

## If something does not work

| What you see | What to do |
|---|---|
| No automatic rollback | At least 20 calls are needed. Use `--seconds 20` |
| `mini-1 has no exam result yet` | The model in use needs one, too, for the comparison |

## Clean up

`git checkout features.json evals/` and `rm -r build`

Next: [Lab 8.4, Cards and neighbours](lab-8-4-cards-and-neighbours.md)
