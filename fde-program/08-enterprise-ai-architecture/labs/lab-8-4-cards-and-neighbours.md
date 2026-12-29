# Lab 8.4: Cards and neighbours

| | |
|---|---|
| **Time** | 75 minutes |
| **Cost** | 0 |
| **AWS services** | none. You do not need a graphics card |
| **You need** | Lessons 8.6 to 8.8 |
| **You learn** | To answer "Why not our own model?" and "Do we need a vector database?" with numbers |

A card for this would cost about 588 USD per month, and the free plan has none. So we calculate and simulate the card. The vector search is real and runs on your computer.

## Step 1: Does it fit?

By hand first: a model with 8 billion parameters at 8 bits, a card with 24 GB of which 90 percent can be used, 128 KB for each token. How many conversations with 8,000 tokens fit?

```bash
python -m serving memory
```

```text
8 billion, 8 bit           8.0           128                103     12       3                38
```

(21.6 GB minus 8 leaves 13.6. One conversation needs about 1.05 GB: 12.)

Now somebody wants to give the whole handbook with 32,000 tokens to the model with every question. How many people can work at the same time?

## Step 2: Taxi, coach, city bus

```bash
python -m serving batching
```

```text
way of working                      minutes  tokens/s  first word p50 s   p99 s  complete p50 s   p99 s
one after the other                    19.7        35             539.9  1046.3           541.8  1047.4
groups of 16, start together            4.7       145              77.1   144.2            81.7   148.6
join at any time, up to 16              2.7       255              14.4    29.1            20.7    40.8
the same, 600 shared tokens kept        2.2       313               0.1     1.9             3.9    15.8
```

A colleague says: "We tested our card, 35 tokens per second. We need nine cards." What do you answer?

## Step 3: Rent or own

```bash
python -m serving cost
```

Open `serving/__main__.py` and look for the assumptions at the top: price of the card, tokens in and out, prices per million. Change **one** of them so that the own card becomes cheaper at 400,000 answers per day. Is your change realistic?

## Step 4: Fifty thousand vectors

```bash
python -m vectors bench
```

```text
index                              build s     MB  ms per question   found of the true ten
exact: compare with all                0.0   25.6             0.97                    100%
HNSW graph, look at 10                 6.7   32.8             0.21                     92%
IVF, open 1 of 256 drawers             0.5   26.1             0.02                     98%
IVF + PQ, 32 bytes per vector          4.2    2.3             0.08                     70%
the same, then rescore the top 100                            0.14                    100%
```

Your times will differ, the last column hardly. Calculate: how long would the exact search take for 5 million? And how much memory for 5 million vectors with 1,024 numbers of 4 bytes each?

<details>
<summary>Answer</summary>

100 times as many: about 0.1 seconds, on one core. Acceptable for one person, not for 50 at once. Memory: 5,000,000 x 1,024 x 4 = 20 GB. Here an index with PQ and rescoring begins to make sense.

</details>

## Step 5: Ten results, or none

```bash
python -m vectors filter
```

Look at the line 1%. Then look into your copilot of Module 5 (`copilot/index.py` or `config.py`): does it filter the role before or after the search? How could you prove it with a test?

## Step 6: Two short answers

Write them as if they were messages, with at most four sentences each:

1. To Harish: "Why don't we run our own model?"
2. To Sofia: "Do we need a vector database?"

## You are finished when

- [ ] you can calculate how many conversations fit into a card
- [ ] you have an answer for the colleague with nine cards
- [ ] both messages contain a number and a "we would decide differently if ..."

## If something does not work

| What you see | What to do |
|---|---|
| `No module named faiss` | `pip install -r requirements.txt` in the `.venv` of this module |
| `bench` takes more than a minute | An older computer. Change `SIZE` to 20,000 |

## Clean up

`git checkout serving vectors`

Next: [Lab 8.5, The gateway on AWS](lab-8-5-the-gateway-on-aws.md)
