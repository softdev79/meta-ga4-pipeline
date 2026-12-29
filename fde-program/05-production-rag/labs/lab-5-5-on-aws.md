# Lab 5.5: On AWS, with a real model

| | |
|---|---|
| **Time** | 90 minutes |
| **Cost** | A few cents for the model. Lambda, S3 and the alarms are inside the free amounts |
| **AWS services** | Lambda, S3, S3 Vectors, Bedrock, CloudWatch, SNS, CloudFormation |
| **You need** | Lab 4.4 (backend and dashboard stacks), lesson 5.9 |
| **You learn** | To run AI without a server, and to know the price of one answer |

> [!TIP]
> You want to spend nothing at all? Then skip this lab for now, and do it when you begin Module 11. [Why](../../00-start-here/03-aws-account.md#first-when-do-you-open-it)

![What you build](../images/aws.png)

## Step 1: The stacks you need

`meridian-backend` makes the login tokens, `meridian-dashboard` shows the page. If they are gone, build them again as in [lab 4.4](../../04-ops-dashboard/labs/lab-4-4-an-address.md).

## Step 2: May you use a model?

In CloudShell:

```bash
cd ~/code && git pull
cd $(dirname $(find . -path "*tools/aws/doctor.py"))
python3 doctor.py --bedrock
```

It says which small model is active in your region. If the answer is no, or your account is very new, go on without a model: everything in this lab works with `Brain=offline` too, and costs nothing.

## Step 3: Deploy

```bash
cd ~/code && cd $(dirname $(find . -path "*05-production-rag/project/pytest.ini"))
./aws/deploy.sh                                       # with a model
./aws/deploy.sh meridian-copilot Brain=offline        # or: without one
```

```text
1/4  Creating or updating the stack
2/4  Uploading the code
3/4  Publishing the policies
4/4  Waiting for the index
{"status": "ok", ...}
PASS  The copilot is ready. Run the Module 4 deploy again, and the Copilot page of the dashboard will use it.
```

Do what it says:

```bash
cd ~/code && cd $(dirname $(find . -path "*04-ops-dashboard/project/package.json")) && ./aws/deploy.sh
```

Open the address of the dashboard, sign in as `sofia`, and ask: "Can a customer rent a pressure cooker?" In lab 5.2 the offline version told you about the warranty. What does the model say?

## Step 4: Change a policy like Sofia

The return period for electronics becomes 14 days. Change clause 1.2 in `policies/returns.md`, then:

```bash
BUCKET=$(aws cloudformation describe-stacks --stack-name meridian-copilot --query "Stacks[0].Outputs[?OutputKey=='PolicyBucket'].OutputValue" --output text)
aws s3 cp policies/returns.md s3://$BUCKET/returns.md
```

Ask about headphones. Still 10 days! Nothing has happened, and that is right. Now publish:

```bash
date | aws s3 cp - s3://$BUCKET/publish.txt
```

Half a minute later it says 14. No release, no programmer. Now break a file on purpose: delete the line `status: active` from `shipping.md`, upload it, and publish. What does the copilot answer now? What do you find in the log?

```bash
aws logs tail /aws/lambda/$(aws cloudformation describe-stacks --stack-name meridian-copilot --query "Stacks[0].Outputs[?OutputKey=='FunctionName'].OutputValue" --output text) --since 10m
```

Repair both files with `git checkout policies/`, upload and publish.

## Step 5: What did it cost?

Every answer writes its own price into the log. Ask ten questions, and add them up. Then calculate: 600 questions a day, 30 days. Is Daniel happy with his limit of 40,000 rupees?

In CloudWatch you find two alarms: one for the daily cost, one for errors. The second has probably rung in step 4. That was the plan.

## Step 6: The exam against the real model

In CloudShell, in the project folder. About 74 questions with a few hundred tokens each, much less than one cent:

```bash
python3 -m pip install --user -r requirements.txt
COPILOT_BRAIN=bedrock python3 -m copilot eval
```

Compare with the offline numbers. Which line got better? Did one get worse? Write both into your [evaluation sheet](../templates/evaluation-sheet.md).

## Clean up

```bash
cd ~/code && cd $(dirname $(find . -path "*tools/aws/stack.sh"))
./stack.sh down meridian-copilot
./stack.sh down meridian-dashboard      # if you do not go on with Module 6 this week
./stack.sh down meridian-backend        # or stop the server
python3 leftovers.py
```

The copilot costs nothing while nobody asks. The server of Module 3 does.

## You are finished when

- [ ] the copilot answers in your published dashboard
- [ ] you have changed a policy without a release
- [ ] you can say what one answer costs
- [ ] everything is deleted or stopped, on purpose

## If something does not work

| What you see | What to do |
|---|---|
| `AccessDeniedException` from Bedrock | Your account may not use this model yet. Deploy with `Brain=offline`, or choose another with `ChatModel=...` from the doctor's list |
| `on-demand throughput isn't supported` | This model needs an inference profile. Take the one that the doctor recommends |
| `Python 3.9` complains in step 6 | CloudShell has an old Python. `sudo dnf install -y python3.13`, then `python3.13 -m pip ...` |
| `FAIL  No index after 2 minutes` | Read the log. Usually a policy file is broken, and its name stands there |
| *Not connected yet* in the dashboard | Run the deploy of Module 4 again. It looks for the copilot stack |

> [!NOTE]
> We tested the function, the template and the script with simulated AWS services and with a pretend model. They did not run in a real AWS account, and our numbers for quality come from the offline version. Yours for the real model are new.

Next: [the project](../project/README.md)
