![A meeting that begins](images/cover.jpg)

# The FDE Lab

**A client, played by the computer. They are impatient, contradict each other, and change their minds.** · 5 clients · 60 to 75 minutes each · free, without internet

Most courses teach you to answer questions. Here you have to *find* them.

You sit in front of people who want something. They do not lie, but they do not tell you everything either: you did not ask. The data has mistakes. In the middle, something changes. And in the end you stand in front of people who are not easily convinced.

## Begin

You need Python 3.11 or newer, nothing else.

```bash
cd fde-program/fde-lab
python -m fdelab
python -m fdelab play meridian-legacy
```

| Client | The mail says | When |
|---|---|---|
| `meridian-legacy` **The locked room** | "We need a dashboard" | after Module 1 |
| `meridian-copilot` **Can we have a chatbot?** | "Everybody has one now" | after Module 5 |
| `kestrel` **Where is my parcel?** | "An AI chatbot for the phones" | Module 14 |
| `sahyadri` **Empty chairs** | "An AI that predicts who will not come" | Module 14 |
| `bluepeak` **Nineteen days** | "An agent that decides and pays" | Module 14 |

> [!WARNING]
> Do not read the files in `scenarios/`, and do not run `teach`, before you have played. You can find out a secret only once.

## Three acts

![Three acts](images/acts.png)

1. **Discovery.** Talk to people. Each question costs three minutes, and nobody has much time. Look at the data. Write down the problem in your own words
2. **Design.** You get tasks and decide. Then a piece of news arrives that does not fit into your plan
3. **Defence.** They ask, you answer in your own sentences

In the game:

| Type | What happens |
|---|---|
| a question | the person answers |
| `/people`, `/talk NAME` | who is there, and go to somebody else |
| `/brief` | the mail once more |
| `/notes` | what you have found out |
| `/data` | get the files of the client, and three questions about them |
| `/next` | go on to the next act |
| `/quit` | stop. Everything is saved |

## Your points

```bash
python -m fdelab report meridian-legacy
```

| | Points of 100 |
|---|---|
| Facts that you found out | 25 |
| How you asked: open, concrete, without a solution in the question | 8 |
| You noticed that two people contradict each other | 4 |
| The questions about the data | 6 |
| The problem in your words | 7 |
| Decisions in the design | 20 |
| Answers in the defence | 30 |

Do not expect many points the first time. Read the report: it shows what you did not ask, and how one could have asked it. Then wait two weeks, and play again with `--new`.

## Five things that bring more than any trick

- "How was it the last time?" instead of "how is it usually?"
- "Can you show me?"
- Ask the person who does the work, not only the one who pays
- "How often? How much? Since when?"
- At the end: "What else should I have asked?"

## With people instead of a computer

```bash
python -m fdelab teach meridian-legacy
```

This prints a page for each person: what they know, what they only say when somebody asks for it, how they talk. Give the pages to three friends or students. One plays the engineer. If you have a group, use the Lab like this.

## With a real language model

Without anything, the people answer with prepared sentences. The program understands you by your words. It is quick and fair, but it does not understand every question. If a sentence goes past it, ask more simply, one thing at a time.

A model can speak more freely, and the rules and points stay the same:

| | |
|---|---|
| `--brain ollama` | A model on your own computer. Free, needs 8 GB of memory ([Ollama](https://ollama.com), `ollama pull llama3.2:3b`) |
| `--brain bedrock` | A model at AWS, a few cents per game. Needs `pip install boto3` and your [account](../00-start-here/03-aws-account.md) |

We tested the offline way thoroughly, and these two only with a stand-in for the model.

## Make your own client

A client is a single file in `scenarios/`: people, facts, contradictions, data, tasks, questions. Copy one, change it, and check it with `python -m pytest -q tests`. Make one about something you know: your uncle's shop, the office of your college. That is an excellent exercise, because you have to think like the client.

Back to the [overview](../README.md) · for the capstone: [Module 14](../14-capstone-hiring/README.md)
