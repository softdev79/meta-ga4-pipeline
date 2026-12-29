# What does it all cost?

*Every lab that touches AWS, with its price. Checked in December 2026, region us-east-1.*

**The short answer:** 54 of the 73 labs cost nothing and need no account, because they run on your computer. The others together cost about **3 to 5 USD**, if you clean up on the same day. New accounts have at least 100 USD of credits.

![What it costs](images/costs.png)

| Lab | What runs in AWS | Allowed on the Free plan? | Per hour | Typical |
|---|---|---|---|---|
| 1.4 A database without an open door | EC2 t3.micro | yes | 0.02 | 0.02 |
| 2.4 A file that proves itself | S3, Lambda, SNS, EventBridge | yes | 0 | 0 |
| 3.4 A real queue | EC2 t3.micro, SQS | yes | 0.02 | 0.06 |
| 4.4 An address for Bhiwandi | S3, CloudFront, and the server of 3.4 | yes | 0.02 | 0.06 |
| 5.5 On AWS, with a real model | Lambda, S3 Vectors, Bedrock | yes, small models | – | 0.05 |
| 6.5 On AWS, with an e-mail for Sofia | Lambda, DynamoDB, Bedrock | yes, small models | – | 0.05 |
| 7.5 A wave on AWS | SQS, Lambda, DynamoDB | yes | 0 | 0 |
| 8.5 The gateway on AWS | Lambda, DynamoDB, Bedrock | yes | – | 0.05 |
| 9.5 A real network | VPC, 2 × EC2 t3.micro | yes | 0.03 | 0.10 |
| 10.6 The harbour on AWS | EC2 m7i-flex.large | yes | 0.10 | 0.30 |
| 11.3 A safe place for the notebook | S3 | yes | 0 | 0 |
| 11.4 to 11.6 Meridian goes live | EC2, RDS, CloudFront, ECR | yes | 0.12 | 1.20 |
| 11.8 Kubernetes by Amazon (**optional**) | EKS, EC2 | **no free offer** for EKS, and perhaps not possible on the Free plan | 0.20 | 0.80 |
| 12.5 Two regions | Lambda, DynamoDB | yes | 0 | 0.01 |
| 12.6 Beside, never over | RDS, and Meridian from 11.4 | yes | 0.14 | 0.40 |
| 13.3 Who has a key? (part B) | CloudTrail, S3 | yes | 0 | 0.05 |
| 14 Your own capstone | what you choose. Rule: at most 1 USD | yes, with Lambda and DynamoDB | – | 0.10 |
| **All together** | | | | **about 3.25** |

All prices in USD, taxes not included. "Typical" is a person who works calmly and deletes everything the same evening.

## What makes it expensive

Not the labs. **Forgetting.** This is what these things cost when they run for a month and nobody looks:

| Forgotten | Per month |
|---|---|
| The big server of labs 10.6 and 11.4 (without its automatic switch) | about 74 USD |
| A Kubernetes control plane in EKS | about 73 USD |
| A NAT gateway. We never use one, many guides on the internet do | about 33 USD |
| The database of lab 11.4 | about 14 USD |
| A small server, t3.micro, with its address and disk | about 12 USD |
| A public address alone | 3.65 USD |

## The four seat belts

1. **The Free plan.** It cannot send you a bill. When the credits are gone, it stops
2. **The budget** of 5 USD with an e-mail ([step 4](03-aws-account.md#step-4-the-alarm))
3. **The servers switch themselves off**: the workbench after 45 quiet minutes, the big servers of Modules 10 and 11 after four hours. The *database* does not
4. **`leftovers.py`** after each lab, and once a month with `--all-regions`

## What is always free

These do not need credits, as long as you stay below: Lambda (1 million starts a month), DynamoDB (25 GB), SQS (1 million messages), SNS (1 million), CloudFront (1 TB a month), CloudWatch (10 alarms). This is why the capstone should be built from these.

## The language models

All AI labs run **without any model** in the cloud: with a small built-in one, or with [Ollama](https://ollama.com) on your computer. If you use Bedrock: 1,000 questions to the copilot with Nova Micro cost less than 0.20 USD.

---

The numbers come from the calculator of [lab 11.7](../11-aws-terraform/labs/lab-11-7-ten-minutes-with-the-cto.md) and from the price pages of AWS: [EC2](https://aws.amazon.com/ec2/pricing/on-demand/), [RDS](https://aws.amazon.com/rds/postgresql/pricing/), [VPC](https://aws.amazon.com/vpc/pricing/), [EKS](https://aws.amazon.com/eks/pricing/), [Bedrock](https://aws.amazon.com/bedrock/pricing/). We have not measured them on a real bill. Look at yours, and tell us if we are wrong.

Next: [The words you will hear](06-glossary.md)
