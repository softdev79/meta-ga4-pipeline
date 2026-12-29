# Lab 6.5: On AWS, with an e-mail for Sofia

| | |
|---|---|
| **Time** | 90 minutes |
| **Cost** | A few cents for the model. Everything else is inside the free amounts |
| **AWS services** | Lambda, DynamoDB, EventBridge Scheduler, SNS, SSM Parameter Store, Bedrock, CloudWatch, CloudFormation |
| **You need** | Lab 5.5 (three stacks) and lab 6.2 |
| **You learn** | To run a workflow that waits for hours, without a computer that waits for hours |

> [!TIP]
> You want to spend nothing at all? Then skip this lab for now, and do it when you begin Module 11. [Why](../../00-start-here/03-aws-account.md#first-when-do-you-open-it)

![What you build](../images/aws.png)

A refund that waits for Priya over the weekend costs you nothing here. No program is running. The state lies in a table.

## Step 1: What must be there

`meridian-backend`, `meridian-dashboard` and `meridian-copilot`. In CloudShell:

```bash
cd ~/code && git pull
cd $(dirname $(find . -path "*tools/aws/stack.sh")) && ./stack.sh list
```

Is one missing? [Lab 4.4](../../04-ops-dashboard/labs/lab-4-4-an-address.md) and [lab 5.5](../../05-production-rag/labs/lab-5-5-on-aws.md).

## Step 2: Deploy

```bash
cd ~/code && cd $(dirname $(find . -path "*06-agents-integration/project/pytest.ini"))
./aws/deploy.sh meridian-agent AlertEmail=you@example.com                    # with a model
./aws/deploy.sh meridian-agent AlertEmail=you@example.com Brain=offline      # or: without one
```

Use your own address. It takes about four minutes:

```text
1/5  Looking for the website from Module 4
2/5  Keys for the two partners
     /meridian/swiftship-key created
     /meridian/deskpoint-secret created
3/5  Creating or updating the stack
4/5  Building and uploading the code (one zip for both functions)
5/5  Asking both functions how they feel
PASS  ...
PASS  ...
Now run the Module 4 deploy again. Then the Copilot and Approvals pages will use the agent.
```

You get an e-mail from AWS with a link, *Confirm subscription*. Click it, otherwise no message will ever come. Then:

```bash
cd ~/code && cd $(dirname $(find . -path "*04-ops-dashboard/project/package.json")) && ./aws/deploy.sh
```

## Step 3: The whole way, once

1. Open the dashboard, sign in as `sofia`, and find a delivered order that ends with 6 or 7.
2. On the page *Copilot*: "Order ... came late, please prepare the refund."
3. Look into your mail. What does the message contain, and what does it **not** contain? Why?
4. Open *Approvals*, and approve.
5. Open the order.

One call out of ten to the partners fails on purpose (`PartnerTrouble=0.1`). Did you notice?

## Step 4: Look into the table

In the console: *DynamoDB*, *Explore items*, the table of the agent. Find:

- `APPROVAL`: the request
- `OPEN#...`: a marker. It exists only while the request is open. What is it for?
- `AUDIT#...`: the story

There is a second table with the checkpoints of the conversations. Entries in it delete themselves after 30 days. Is this right for Meridian? Who must decide that?

## Step 5: The clock

A refund can be approved while the backend is away. On AWS a clock looks every 15 minutes: *EventBridge*, *Schedules*. You do not have to wait. Do it by hand:

```bash
F=$(aws cloudformation describe-stacks --stack-name meridian-agent --query "Stacks[0].Outputs[?OutputKey=='AgentFunction'].OutputValue" --output text)
aws lambda invoke --function-name $F --payload '{"job": "finish-refunds"}' --cli-binary-format raw-in-base64-out /tmp/out.json && cat /tmp/out.json
```

If you like, repeat step 4 of lab 6.3 here: stop the server of Module 3, approve a refund, start the server, and call the clock.

## Step 6: Where is the key?

The key for SwiftShip was made by the script. You have never seen it, and it stands in no file. Where is it?

```bash
aws ssm get-parameter --name /meridian/swiftship-key --query Parameter.Value --output text
aws ssm get-parameter --name /meridian/swiftship-key --with-decryption --query Parameter.Value --output text | wc -c
```

The first command shows only the locked version. Who in your company should be allowed to run the second one?

## Clean up

```bash
cd ~/code && cd $(dirname $(find . -path "*tools/aws/stack.sh"))
./stack.sh down meridian-agent
./stack.sh down meridian-copilot
./stack.sh down meridian-dashboard
./stack.sh down meridian-backend
aws ssm delete-parameters --names /meridian/swiftship-key /meridian/deskpoint-secret
python3 leftovers.py
```

## You are finished when

- [ ] you got an e-mail, and approved a refund in your published dashboard
- [ ] you can explain what waits when nothing is running
- [ ] everything is deleted, on purpose

## If something does not work

| What you see | What to do |
|---|---|
| No e-mail | Look in spam for *AWS Notification - Subscription Confirmation*, and click the link |
| `FAIL  ... Last answer:` | The script shows the command for the log. The last lines name the problem |
| `AccessDeniedException` from Bedrock | Deploy again with `Brain=offline` |
| *Not connected yet* in the dashboard | Run the deploy of Module 4 again |
| The model does strange things | Small models do. Write the question into `evals/cases.jsonl`, and try `ChatModel=` with a larger one |

> [!NOTE]
> We tested the functions in the real Lambda image with simulated AWS services and with a pretend model. They did not run in a real AWS account.

Next: [the project](../project/README.md)
