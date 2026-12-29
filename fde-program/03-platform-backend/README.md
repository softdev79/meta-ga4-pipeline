![The Platform Backend](images/cover.jpg)

# Module 3: The Platform Backend

**Orders, payments and live updates that stay right under pressure** · 7 weeks · about 65 hours · AWS cost: less than 1 USD from your credits

At the last Diwali sale Meridian had 25 pans and sold 60. Every Monday Sofia's team gives money back to people who paid twice. And Arjun presses F5 all day.

You build the backend that ends this. It takes orders and payments, holds the goods, tells everybody what happened, and stays correct when sixty people press the same button in the same second.

## After this module you can

- design an API that strangers can use without calling you
- prevent overselling and double orders, and prove it with a test
- work with a payment partner that sends signed messages, twice, late or wrong
- build event-driven parts that lose nothing in a crash
- send live updates over WebSockets that survive bad networks
- find out in two minutes what happened at 14:05

## Your plan

| Week | Read | Do |
|---|---|---|
| 1 | [3.1 An API is a promise](lessons/01-an-api-is-a-promise.md) · [3.2 All or nothing](lessons/02-all-or-nothing.md) | Start the backend, read `domain.py` and `schemas.py` in the [project](project/) |
| 2 | [3.3 Sixty customers, twenty-five pans](lessons/03-sixty-customers.md) · [3.4 The customer in the tunnel](lessons/04-the-customer-in-the-tunnel.md) | [Lab 3.1: Your first order](labs/lab-3-1-your-first-order.md) |
| 3 | [3.5 Messages about money](lessons/05-messages-about-money.md) | [Lab 3.2: Sixty customers](labs/lab-3-2-sixty-customers.md) |
| 4 | [3.6 Tell everybody](lessons/06-tell-everybody.md) · [3.7 Live](lessons/07-live.md) | [Lab 3.3: The crash and the live screen](labs/lab-3-3-crash-and-live.md) |
| 5 | [3.8 Who are you?](lessons/08-who-are-you.md) · [3.9 What happened at 14:05?](lessons/09-what-happened.md) | [Lab 3.4: A real queue](labs/lab-3-4-a-queue-in-aws.md) on AWS |
| 6–7 | [Quiz](quiz.md) | [Project: Five hundred coupons](project/README.md) |

You need Python from [Module 2](../02-ingestion-pipeline/README.md) and a little SQL from [Module 1](../01-fde-launchpad/README.md). For lab 3.2 also Docker.

## What is in this folder

| | |
|---|---|
| [lessons/](lessons/) | Nine lessons of about twelve minutes |
| [labs/](labs/) | Four labs with every command and the result you should see |
| [project/](project/README.md) | The project of this module, the complete backend and 72 tests |
| [templates/](templates/) | Failure table and API change, with a [finished example](templates/examples/) |
| [quiz.md](quiz.md) | 20 questions with answers |
| [slides/](slides/) | A slide deck for teachers and for a quick look back |
| [handbook/](handbook/) | Everything as one PDF, to print or to read offline |

## What does it cost?

| Lab | AWS services | Free plan | Cost if you delete it the same day |
|---|---|---|---|
| 3.1, 3.2, 3.3 | none | | 0 |
| 3.4 | EC2 t3.micro, SQS, Systems Manager, CloudWatch | yes | about 0.02 USD per hour, from your credits |

Next module: [Module 4, The Ops Dashboard](../04-ops-dashboard/README.md)
