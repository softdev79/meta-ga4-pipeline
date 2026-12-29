![The FDE Program](00-start-here/images/cover.jpg)

# Become a Forward Deployed Engineer

**A complete, free learning path from zero to a portfolio.** 14 modules · 127 lessons · 73 labs · 14 projects · 17 months at ten hours a week

A *forward deployed engineer* (FDE) goes to a client, finds the real problem, builds the solution there, and stays until people use it. Half engineer, half detective, and the person whom both sides trust.

Here you learn it with a single client, from the first conversation to the red alarm at 06:25: **Meridian Retail**, an invented company with 42 shops, a locked server room and people who all want something different.

- **For beginners.** Never programmed? A [two-week primer](00-start-here/02-primer.md) comes first
- **Nearly free.** 54 of 73 labs need no account at all. The others fit into a free AWS account and cost 3 to 5 USD of its credits, [all together](00-start-here/05-free-tier-ledger.md)
- **To do, not to watch.** Every lab has all commands, the result you should see, what to do when it does not work, and how to delete everything again
- **Also without a cloud AI.** The AI labs run offline. A real model is optional

## Start

**→ [Start here](00-start-here/README.md)**, one evening. Then [Module 1](01-fde-launchpad/README.md).

![The map](00-start-here/images/map.png)

## The modules

| | Module | You build | Weeks | AWS |
|---|---|---|---|---|
| **0** | [Start here](00-start-here/README.md) | your computer, the primer, your plan | 0 – 2 | 0 |
| **1** | [The FDE Launchpad](01-fde-launchpad/README.md): role, SQL, old data | a site survey, and a key that opens exactly one door | 5 | 1 cent |
| **2** | [The Ingestion Pipeline](02-ingestion-pipeline/README.md): production Python | a nightly job that loses nothing, even without electricity | 5 | 0 |
| **3** | [The Platform Backend](03-platform-backend/README.md): orders, payments, real-time | an API in which 60 people want the last 25 pans | 7 | cents |
| **4** | [The Ops Dashboard](04-ops-dashboard/README.md): React, TypeScript | a live screen for the packing hall | 4 | cents |
| **5** | [The New Ask](05-production-rag/README.md): production RAG | an assistant with sources that can say "I do not know" | 4 | cents |
| **6** | [From Answering to Acting](06-agents-integration/README.md): agents | an agent that prepares a refund and waits for a person | 5 | cents |
| **7** | [The Scale Question](07-system-design/README.md): system design | a design for Black Friday, and the rehearsal | 5 | 0 |
| **8** | [Scaling the AI Layer](08-enterprise-ai-architecture/README.md) | a gateway that counts, limits and changes models | 4 | cents |
| **9** | [Prepping the Ground](09-linux-networking-shell/README.md): Linux, networks, shell | a sick server, healed, and hardened | 4 | 10 cents |
| **10** | [Containerizing Meridian](10-docker-kubernetes/README.md): Docker, Kubernetes, GitOps | the whole platform in a cluster that heals itself | 5 | 30 cents |
| **11** | [Going Live](11-aws-terraform/README.md): AWS, Terraform, CI/CD · *elective* | Meridian on the internet, built and removed with one command | 9 | 1 – 2 USD |
| **12** | [Making It Bulletproof](12-reliability-ha-dr/README.md) · *elective* | a failover, a restore, a game day | 4 | 40 cents |
| **13** | [Enterprise Sign-Off](13-security-incident-response/README.md): security · *elective* | ten holes found and closed, an incident survived | 3 | cents |
| **14** | [Capstone and Hiring](14-capstone-hiring/README.md) · *elective* | a **new** client in five days, a portfolio, interviews | 4 | up to 1 USD |
| | [The FDE Lab](fde-lab/README.md) | talks with difficult clients, played by the computer | any time | 0 |

## What is in each module

```text
NN-name/
  README.md       the story, a plan week by week, the costs
  lessons/        8 to 10 lessons of about ten minutes, with pictures and questions
  labs/           step by step, with the results you should see
  project/        the task without a solution, the rubric, and all the code
  templates/      papers from real work (plans, runbooks, reports), with finished examples
  quiz.md         20 questions with answers
  slides/         PowerPoint with notes for the speaker
  handbook/       the whole module as one PDF
  images/         all diagrams and illustrations
```

Also as books: [the program guide](00-start-here/handbook/program-guide.pdf) (the overview for you, your teacher or your parents) and [the interview book](14-capstone-hiring/handbook/interview-book.pdf) (109 questions with answers).

## Six steps, again and again

![The loop](00-start-here/images/loop.png)

Every module goes the same way: talk, decide, build, bring it out, show it, write it down. In the first month it feels slow. In the last one you do it in five days.

## What you can say at the end

- "I have sat in front of a client who wanted the wrong thing, and we found the right one"
- "My system was attacked, overloaded and unplugged. I know what it does then, because I have tried it"
- "I know what it costs, and who has the key"

## Honest notes

- **What was tested:** all code has tests, and the local labs were played through. For AWS we have **not** used a real account: templates and scripts were checked with linters, simulators and real containers. If something is different in your account, look at the table at the end of the lab first
- **Prices and versions** are from December 2026. They change
- **Meridian and all people are invented.** So are the clients of the capstone
- **Independent:** this is a self-study path that follows the usual topics of FDE programs. It is not connected with any training company, and gives no certificate and no promise of a job. What you can show and explain is worth more
- The notes about law (India, data protection) are for learning. They are no legal advice

For teachers and for people who want to change something: [the studio](tools/studio/README.md) builds all pictures, slides and PDFs from text files. Helpers for AWS are in [tools/aws](tools/aws/), for your computer in [tools/setup](tools/setup/).
