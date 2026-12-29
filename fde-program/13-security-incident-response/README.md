![The gate of a castle at night](images/cover.jpg)

# Module 13: Enterprise Sign-Off

**Security hardening and incident response** · 3 weeks · about 40 hours · AWS cost: 0 to 0.05 USD

Meera has a green pen. Without her signature nothing goes live. She does not ask "is it safe?" She asks: "Who could come in, how would you notice, and what do you do in the first hour?"

In this module you change sides. You break into a portal in ten ways, and close each one. You find out who has a key to your account. And one morning at 06:25 the phone rings, somebody is inside, and Priya has a call with the board at ten.

## After this module you can

- draw a threat model, and say which three things come first
- explain and close ten frequent holes in web programs
- find rights that are too large, and keys that nobody remembers
- check that an encrypted line ends at the right person
- know the parts of your software, and decide about known holes
- lead the first hour of an incident without destroying the evidence
- get a signature, with proofs instead of adjectives

## Your plan

| Week | Read | Do |
|---|---|---|
| 1 | [13.1 Think like a thief](lessons/01-think-like-a-thief.md) · [13.2 Ten holes in one weekend](lessons/02-ten-holes-in-one-weekend.md) · [13.3 Who may do what?](lessons/03-who-may-do-what.md) | [Lab 13.1: The red pen](labs/lab-13-1-the-red-pen.md), [Lab 13.2: Break in](labs/lab-13-2-break-in.md), [Lab 13.3: Who has a key?](labs/lab-13-3-who-has-a-key.md) |
| 2 | [13.4 Secrets and envelopes](lessons/04-secrets-and-envelopes.md) · [13.5 What others have written](lessons/05-what-others-have-written.md) · [13.6 Would we notice?](lessons/06-would-we-notice.md) | [Lab 13.4: Show me your passport](labs/lab-13-4-show-me-your-passport.md), [Lab 13.5: The ingredients](labs/lab-13-5-the-ingredients.md) |
| 3 | [13.7 The first hour](lessons/07-the-first-hour.md) · [13.8 The clocks that run](lessons/08-the-clocks-that-run.md) · [13.9 The signature](lessons/09-the-signature.md) | [Lab 13.6: 06:25](labs/lab-13-6-0625.md), [Project: The green pen](project/README.md), [Quiz](quiz.md) |

## What is in this folder

| | |
|---|---|
| [lessons/](lessons/) | Nine lessons of about ten minutes |
| [labs/](labs/) | Six labs, only half of one needs an account |
| [project/](project/README.md) | The project, the leaky portal, the audit, the impostor, the scanners, the incident drill |
| [templates/](templates/) | [Threat model](templates/threat-model.md) ([example](templates/examples/threat-model-agent.md)), [incident report](templates/incident-report.md) ([example](templates/examples/incident-report-example.md)), [runbook for a stolen key](templates/runbook-stolen-key.md), [personal data sheet](templates/personal-data.md), [readiness review](templates/readiness-review.md), [security questionnaire](templates/security-questionnaire.md) ([model answers](templates/examples/security-questionnaire-meridian.md)) |
| [quiz.md](quiz.md) | 20 questions with answers |
| [slides/](slides/) | A slide deck for teachers and for a quick look back |
| [handbook/](handbook/) | Everything as one PDF, to print or to read offline |

## What does it cost?

| Lab | AWS services | Free plan | Cost |
|---|---|---|---|
| 13.1, 13.2, 13.4, 13.5, 13.6 | none | | 0 |
| 13.3, part B | IAM, CloudTrail, S3 settings | yes | the first trail is free, some cents per month for its bucket |

> [!WARNING]
> What you learn here is allowed only on your own systems, or with a written permission. Everything in this folder runs on your own computer, or reads your own account. The parts about law show an engineer what to expect. They are not legal advice.

Next module: [Module 14, Capstone and Hiring Readiness](../14-capstone-hiring/README.md)
