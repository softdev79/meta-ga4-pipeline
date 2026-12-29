# Lab 5.2: Ask the book

| | |
|---|---|
| **Time** | 75 minutes |
| **Cost** | 0. No model, no account |
| **You need** | Lessons 5.2 to 5.5 |
| **You learn** | To see what a search finds, and to make it better without touching the code |

## Step 1: Read the book in

```bash
cd fde-program/05-production-rag/project
python -m venv .venv && source .venv/bin/activate      # Windows without WSL: .venv\Scripts\activate
pip install -r requirements.txt
python -m copilot ingest
```

```text
Indexed 80 chunks from 11 documents. Version 4bf1d7e8888a, made with offline-hash-512.
```

There are twelve policies in `policies/`. Why only eleven? Find the one that was left out, and the line that did it.

## Step 2: The first question

```bash
python -m copilot ask "How many days does a customer have to return shoes?" --explain
```

```text
Clothing and shoes can be returned within 30 days after delivery. Clothes and shoes may be tried on indoors. Shoes with marks on the sole are not accepted.
  source: Returns policy, 1.1
  source: Returns policy, 2.2
  outcome: answered  notes: -  brain: offline-extract
  0.0328  evidence 1.00  [returns 1.1] Clothing and shoes can be returned within 30 days after delivery.
  0.0320  evidence 0.45  [returns 1.2] Electronics can be returned within 10 days after delivery.
  0.0313  evidence 0.81  [returns 2.2] Clothes and shoes may be tried on indoors. Shoes with marks on the sole are not accepted.
  0.0310  evidence 0.45  [returns 1.3] Everything else, such as kitchen items, toys and things for the home, can be returned with
```

The first number is the place in the search. The second is the evidence: how much of the question this clause covers. Why are there two sources in the answer, and not four?

Now two questions in one:

```bash
python -m copilot ask "Can shoes be returned after 20 days, and who pays for the pick-up?"
```

## Step 3: Same question, other person

```bash
python -m copilot ask "How much can a support agent refund?" --role support
python -m copilot ask "How much can a support agent refund?" --role ops
```

The first gets the number, the second a general rule. Add `--explain`. Does the second list show anywhere that there is a secret document?

## Step 4: The headphones

```bash
python -m copilot ask "How long can a customer return headphones?" --explain
```

```text
I could not find this in Meridian's policies. Please ask the policy owner; I have noted the question.
  outcome: not_covered  notes: -  brain: offline-extract
  0.0320  evidence 0.27  [returns 1.2] Electronics can be returned within 10 days after delivery.
  ...
```

The right clause is on place one, and still it says no. The search does not know that headphones are electronics. Open `policies/glossary.json` and find out how it is solved for *earphones*. Add a line for *headphones*. Then:

```bash
python -m copilot ingest
python -m copilot ask "How long can a customer return headphones?"
```

```text
Electronics can be returned within 10 days after delivery. An electronic item that has been opened is taken back only if it is faulty or not as described on the website.
  source: Returns policy, 1.2
  source: Returns policy, 2.3
```

One line, no code, and you have even got the exception that cost Meridian 3,400 rupees. Which other words for electronics would customers use? Add three. Do **not** invent twenty: each one needs somebody who has heard it.

## Step 5: Three knives

```bash
python -m copilot compare
```

Compare your table with the one in lesson 5.3. In which column is the difference between the knives largest? Say in one sentence why.

## Step 6: Where does it lie?

```bash
python -m copilot ask "Can a customer rent a pressure cooker?" --explain
```

```text
Pressure cookers have a warranty of 5 years. Mixer jars and non-stick pans have a warranty of 2 years.
  source: Warranty, 1.3
```

True, with a source, and no answer to the question. The word *rent* stands nowhere in the policies, and *pressure cooker* covers most of the question. Find two more questions of this kind. Write them down, you need them in lab 5.3.

## Step 7, if you like: a real model at home

With 8 GB of free memory you can run a small model with [Ollama](https://ollama.com). It is free, and nothing leaves your computer:

```bash
ollama pull llama3.2:3b && ollama pull nomic-embed-text
export COPILOT_BRAIN=ollama
python -m copilot ingest
python -m copilot ask "Can a customer rent a pressure cooker?"
```

Is it more honest? Is it slower? Set it back with `unset COPILOT_BRAIN` and run `ingest` again.

## You are finished when

- [ ] you can explain why the headphones were not found, and why now they are
- [ ] you know which document is not in the index, and why
- [ ] you have three questions where the copilot answers and should not

## If something does not work

| What you see | What to do |
|---|---|
| `There is no index yet` or an error about the index | Run `python -m copilot ingest` first |
| The glossary changes nothing | Is it valid JSON, with a comma after each line but the last? Did you run `ingest`? |
| An error about another embedding | The index was made with another brain. Run `ingest` again |

## Clean up

`rm -rf build/` deletes the index and your questions. Keep your words in the glossary if they were good.

> [!NOTE]
> Steps 1 to 6 show real outputs. Step 7 we tested only with a pretend Ollama server, because our test computer could not download the models.

Next: [Lab 5.3, The exam](lab-5-3-the-exam.md)
