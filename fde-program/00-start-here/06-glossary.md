# The words you will hear

*In plain English. The number says in which module you meet the word properly. Nobody knows them all on the first day.*

## The job

| Word | Means |
|---|---|
| **FDE**, forward deployed engineer | An engineer who works at the client, finds the real problem and builds the solution there (1) |
| **Stakeholder** | Somebody who cares how it ends: pays, uses it, or could stop it (1) |
| **Discovery** | The days in which you ask and look, before you build (1) |
| **Site survey** | One page: what is there, who does what, where does it hurt (1) |
| **PRD** | Product requirements document: problem, number, what is in, what is out (1) |
| **SOW** | Statement of work: who delivers what until when, and how both see that it is finished (1) |
| **ADR** | Architecture decision record: one decision with its reason, on one page (1) |
| **Scope creep** | The task grows a little every day until nothing gets finished (1) |
| **Pilot** | A small, real test with a few people and a date for the decision (5) |
| **Runbook** | What to do when it happens, with commands to copy (2, 12) |
| **SLA, SLO, SLI** | The promise to the client, the goal you set yourself, the thing that you measure (12) |
| **Capstone** | Your final project (14) |

## Data

| Word | Means |
|---|---|
| **SQL** | The language in which you ask a database (1) |
| **Primary key** | The number that belongs to one row only (1) |
| **Join** | Bring two tables together over a common column (1) |
| **Index** | A sorted list that makes searching fast, and writing a little slower (1) |
| **Transaction** | Several changes: all of them or none (3) |
| **Schema** | The plan of the tables: which columns, which kinds (1, 2) |
| **Pipeline** | A chain of steps that carries data from one place to another (2) |
| **Idempotent** | Do it twice, and the result is the same as once (2, 3) |
| **Watermark** | A bookmark: "I have read up to here" (2) |
| **Quarantine** | A separate table for broken lines, with the reason (2) |
| **Upsert** | Update if it is there, insert if it is not (2) |
| **Replica** | A second copy of a database that follows the first one (7, 12) |

## Programs that talk

| Word | Means |
|---|---|
| **HTTP** | The language of the web: a question, an answer, a number like 200 or 404 (primer) |
| **API** | A web page for programs (3) |
| **JSON** | A way to write data as text: `{"pieces": 2}` (primer) |
| **Endpoint** | One address of an API with one task (3) |
| **Webhook** | They call you when something happens, instead of you asking all the time (3) |
| **WebSocket** | A line that stays open, so that news arrives at once (3, 4) |
| **Queue** | A waiting line for tasks. Who sends does not have to wait for who works (3) |
| **Dead-letter queue** | Where tasks go that failed five times (3) |
| **Race condition** | Two do something at the same time, and the result depends on who was faster (3) |
| **Token** | (a) A ticket that says who you are (3). (b) A piece of a word for a language model (5) |
| **CORS** | The browser's rule about which page may call which API (4) |
| **Cache** | A copy close by, so that you do not have to ask again. It may be old (7) |
| **Latency** | How long you wait for an answer (7) |
| **p95** | 95 of 100 are faster than this number (7) |
| **Load balancer** | Spreads the visitors over several servers (7) |
| **Backpressure** | "Please slow down, I cannot keep up" (7) |

## The dashboard

| Word | Means |
|---|---|
| **Component** | A building block of a page that you can use again (4) |
| **State** | What a page remembers at this moment (4) |
| **TypeScript** | JavaScript that checks before running whether the pieces fit (4) |
| **Accessibility** | It works for people who cannot see colours, use no mouse, or have a screen reader (4) |

## AI

| Word | Means |
|---|---|
| **LLM** | Large language model: a program that continues text, very well (5) |
| **Prompt** | What you write to the model (5) |
| **RAG** | Retrieval-augmented generation: first search in your documents, then answer with what was found (5) |
| **Embedding** | A text as a list of numbers. Similar meaning, similar numbers (5) |
| **Vector store** | A database that finds similar lists of numbers quickly (5, 8) |
| **Hallucination** | The model says something wrong, and sounds sure (5) |
| **Eval** | An exam for an AI: questions with known good answers, repeated after each change (5) |
| **Agent** | A model that may use tools and decides on the next step itself (6) |
| **Tool call** | The model asks your program to do something. Your program decides whether it does (6) |
| **MCP** | A common plug between AI programs and tools (6) |
| **Prompt injection** | Somebody hides an order to the AI in a text that it reads (5, 6) |
| **Human in the loop** | A person has to say yes first (6) |
| **Gateway** | One door for all models: counts, limits, changes over (8) |
| **Fine-tuning** | To train a model further with your own examples. Rarely the first step (8) |

## Machines

| Word | Means |
|---|---|
| **Terminal, shell** | The window in which you write instead of clicking (primer, 9) |
| **SSH** | A safe way to open the terminal of another computer (9) |
| **DNS** | The phone book of the internet: from name to number (9) |
| **Port** | A numbered door of a computer. 443 is the web, 5432 is PostgreSQL (9) |
| **Firewall** | Decides who may go through which door (9) |
| **Subnet, CIDR** | A part of a network. `10.0.1.0/24` means 256 addresses (9) |
| **TLS** | The lock in the browser: nobody on the way can read it (9, 13) |
| **Container** | A program with everything it needs, in a box that runs the same everywhere (10) |
| **Image** | The frozen template from which containers are started (10) |
| **Kubernetes** | Keeps many containers alive on many computers (10) |
| **Pod** | The smallest thing in Kubernetes: one or a few containers together (10) |
| **GitOps** | What is in Git is what runs. Nobody changes it by hand (10) |

## The cloud

| Word | Means |
|---|---|
| **Region** | A place in the world with data centres: Mumbai, Virginia (11) |
| **Availability zone** | One or more data centres in a region, with their own electricity (11, 12) |
| **EC2, RDS, S3, Lambda** | At AWS: a computer, a database, a store for files, a function without a server (1 to 11) |
| **VPC** | Your own fenced network in the cloud (9, 11) |
| **IAM** | Who may do what in the account (9, 13) |
| **Role** | Rights that somebody puts on for a short time, like a jacket (11, 13) |
| **Terraform** | You write down what should be there, and it builds it (11) |
| **State** | (Terraform) The notebook with what was built (11) |
| **Drift** | Somebody changed something by hand, and the plan does not fit any more (11) |
| **CI/CD** | A robot that tests every change, and brings it out (11) |
| **Rollback** | Back to the version before (11) |
| **Bedrock** | Language models as a service from AWS (5) |

## When it burns

| Word | Means |
|---|---|
| **Incident** | Something is broken, and people notice it (12) |
| **RPO** | How much data you may lose: "at the most five minutes" (12) |
| **RTO** | How long it may take until it runs again (12) |
| **Failover** | The second one takes over because the first one is gone (12) |
| **Postmortem** | The honest page afterwards: what happened, why, what do we change. Without blame (12) |
| **Least privilege** | Nobody gets more rights than needed (1, 13) |
| **Threat model** | Think like a thief before one comes (13) |
| **Secret** | Password, key, token. Never in Git (13) |
| **Red team** | Friends who attack you, with permission (14) |

Is a word missing? Write it down with your own explanation. If you can explain it to somebody who does not program, you have understood it.

Next: [Your client: Meridian Retail](07-meridian.md)
