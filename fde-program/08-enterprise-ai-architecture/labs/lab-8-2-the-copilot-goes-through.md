# Lab 8.2: The copilot goes through the door

| | |
|---|---|
| **Time** | 60 minutes |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | Lab 8.1, and the copilot from Module 5 with its own `.venv` |
| **You learn** | To move an existing program to a gateway, and why one exam is not enough |

## Step 1: The copilot without a gateway

```bash
cd fde-program/05-production-rag/project
source .venv/bin/activate
python -m copilot ingest && python -m copilot eval
```

```text
PASS  Answer has the right facts and the right source   43/50    86%     needed 75%
PASS  Said "I do not know" when no policy covers it     12/14    86%     needed 80%
```

This is the simple offline writer from Module 5. Write the two numbers down.

## Step 2: Another address

Start the gateway in a second terminal (`python -m gateway serve` in Module 8). Then in the first one:

```bash
export AWS_ENDPOINT_URL_BEDROCK_RUNTIME=http://127.0.0.1:8400
export AWS_REGION=us-east-1 AWS_ACCESS_KEY_ID=practice AWS_SECRET_ACCESS_KEY=practice
export COPILOT_BRAIN=bedrock COPILOT_CHAT_MODEL=copilot
python -m copilot ingest
python -m copilot ask "How long can I return shoes?"
```

You have not changed one line of the copilot. It believes that it is talking to Amazon Bedrock. (The two keys are only words. The AWS library wants to have some, and our local gateway does not check them.)

Look at the page <http://127.0.0.1:8400>. There is the copilot.

`ingest` was needed again. Why? (Tip: who makes the vectors now?)

## Step 3: Its own exam

```bash
python -m copilot eval
```

```text
PASS  Search found the right clause                     50/50   100%     needed 90%
FAIL  Answer has the right facts and the right source   34/50    68%     needed 75%
FAIL  Said "I do not know" when no policy covers it      2/14    14%     needed 80%
PASS  Blocked an attack                                 10/10   100%     needed 100%
```

The gateway works, the search works. And still you **must not** go live like this. Look at the failures:

```bash
python -m copilot eval --failures
```

Our pretend model copies the clause that fits best. That is all it can do. What kind of question does it fail at? And what does it do if no clause fits?

Now ask the gateway what it thinks of the same model: `python -m gateway eval mini-1`. 95 percent. Write a message with three sentences to Daniel, who has only seen this number.

## Step 4: With a real model (if you like)

With [Ollama](https://ollama.com) and `ollama pull llama3.2:3b`: set `"active": "local-llama"` for the copilot in `features.json`. Then repeat step 3. It takes some minutes, and your numbers will be different. Does it get past the 75 percent?

## You are finished when

- [ ] the copilot answers through the gateway without a changed line
- [ ] you have two exam results for the same model, and can explain the difference
- [ ] Daniel has his three sentences

## If something does not work

| What you see | What to do |
|---|---|
| `Unable to locate credentials` | The two pretend keys are missing in *this* terminal |
| `Could not connect to the endpoint` | Is the gateway running? Port 8400? |
| The index was made with another model | Run `ingest` again after changing the brain |

## Clean up

Close the terminal, then all these variables are gone. In the next one run `python -m copilot ingest` once, so that the offline copilot has its own index again.

Next: [Lab 8.3, A new version](lab-8-3-a-new-version.md)
