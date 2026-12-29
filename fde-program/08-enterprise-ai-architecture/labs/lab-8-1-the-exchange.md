# Lab 8.1: The exchange

| | |
|---|---|
| **Time** | 90 minutes |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | Python 3.11 or newer, lessons 8.1 and 8.2 |
| **You learn** | One door for all models, plan B, and budgets that really stop something |

The models in this lab are **pretend models**. They know the answers of our exam and make mistakes as often as we tell them. So everything is free, fast, and the same for everybody. The gateway around them is real.

## Step 1: Start

```bash
cd fde-program/08-enterprise-ai-architecture/project
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m gateway status
```

```text
feature    active    candidate       plan B    budget per day
--------------------------------------------------------------
copilot    mini-1    -               large-1   2.0 USD
agent      large-1   -               mini-1    5.0 USD
summaries  mini-1    -               -         0.5 USD
```

Open `features.json` next to it. Which feature has no plan B?

## Step 2: One call

```bash
python -m gateway serve
```

In a second terminal:

```bash
curl -i -X POST http://127.0.0.1:8400/model/copilot/converse -H 'content-type: application/json' -d '{"messages":[{"role":"user","content":[{"text":"Rule: Gift cards are valid for 12 months and cannot be exchanged for money.\nQuestion: How long is a gift card valid?\nAnswer in one short sentence."}]}]}'
```

```text
HTTP/1.1 200 OK
x-gateway-model: mini-1
x-gateway-cached: false
x-gateway-trace: 5cb582657dd143df

{"output":{"message":{"role":"assistant","content":[{"text":"A gift card is valid for 12 months."}]}},
 "stopReason":"end_turn","usage":{"inputTokens":35,"outputTokens":8},"metrics":{"latencyMs":186}}
```

Send it a second time. What changes in the headers and in `latencyMs`? Then look at the line in the first terminal. What is **not** in it?

## Step 3: Change the model without a restart

Leave the service running. Change `"active": "mini-1"` to `"large-1"` for the copilot in `features.json`, save, and send the question again. Which model answers now, and why does the answer not come from the cache? Change it back.

## Step 4: Traffic, and an outage

Open <http://127.0.0.1:8400>. Then send people:

```bash
python -m gateway traffic --url http://127.0.0.1:8400
```

![The fleet](../images/screen-fleet.jpg)

Now stop the service with Ctrl+C and break a model. (This works only without `--url`, because the program must be able to switch the model off.)

```bash
python -m gateway traffic --break mini-1 --seconds 8
```

```text
  event: all_models_failed summaries
  ...
  75 cached, 55 answered, 20 rescued by plan B, 10 ServiceUnavailableException
```

Give *summaries* a plan B in `features.json`, and run it again. How many errors are left?

## Step 5: The bill

```bash
python -m gateway report
```

Answer Daniel's question in one sentence: "Who was that?" Which feature costs the most, and why?

## Step 6: The budget is empty

Set the budget of the agent to `0.0005` and that of summaries to `0.00001`. Take a new notebook for the bookkeeping, so that you begin at zero:

```bash
GATEWAY_DATA=build/lab.db python -m gateway traffic --seconds 8
GATEWAY_DATA=build/lab.db python -m gateway report
```

```text
  83 cached, 66 answered, 11 ServiceQuotaExceededException

feature    model      answers  ...  USD per 1,000    ms
agent      large-1          9              0.0757   447
agent      mini-1          24              0.0032   136
summaries  mini-1           3              0.0034   126
```

Both budgets were used up. Why did one feature go on, and the other stop? Which of the two would you choose for a chat with customers?

## You are finished when

- [ ] you have changed the model without a restart
- [ ] an outage of mini-1 causes no error any more
- [ ] a budget has stopped something

## If something does not work

| What you see | What to do |
|---|---|
| `address already in use` | Another program uses port 8400. Is an old gateway still running? |
| `403` or `Unknown key` | You are talking to the one on AWS. Locally no key is needed |
| `ThrottlingException` during traffic | The limit per minute. That is right, our crowd is impatient |

## Clean up

`git checkout features.json models.json` and `rm -r build`. The commands of the next labs change these files, too.

Next: [Lab 8.2, The copilot goes through the door](lab-8-2-the-copilot-goes-through.md)
