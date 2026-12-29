# Lab 8.5: The gateway on AWS

| | |
|---|---|
| **Time** | 90 minutes |
| **Cost** | about 0. With real models less than 0.05 USD |
| **AWS services** | Lambda with a function URL, Parameter Store, DynamoDB, EventBridge Scheduler, CloudWatch, SNS |
| **You need** | An [AWS account](../../00-start-here/03-aws-account.md), labs 8.1 and 8.3 |
| **You learn** | A small, serverless gateway with keys, budgets, a nightly exam and a dashboard |

> [!TIP]
> You want to spend nothing at all? Then skip this lab for now, and do it when you begin Module 11. [Why](../../00-start-here/03-aws-account.md#first-when-do-you-open-it)

![What you build](../images/aws.png)

## Step 1: Put it there

In CloudShell:

```bash
cd ~/code && git pull
cd $(dirname $(find . -path "*08-enterprise-ai-architecture/project/pytest.ini"))
./aws/deploy.sh meridian-gateway AlertEmail=you@example.com
```

It begins with pretend models, so no question costs anything. The script creates one key for each feature. You do not see the keys, and you do not have to. They lie encrypted in Parameter Store.

At the end stands `PASS`, the address, and two lines that begin with `export`. Copy them.

## Step 2: Without a key

```bash
URL=...   # the address from step 1, it ends with a /
curl -s -X POST "${URL}model/copilot/converse" -d '{}' -H 'content-type: application/json'
curl -s "${URL}fleet"
```

The first one says `Unknown key.`, the second one `Unknown path.` Why does the page with the fleet not exist on the internet?

Now with the key of the **agent**, at the door of the **copilot**:

```bash
KEY=$(aws ssm get-parameter --name /meridian/gateway/keys/agent --with-decryption --query Parameter.Value --output text)
curl -s -X POST "${URL}model/copilot/converse" -H "Authorization: Bearer $KEY" -H 'content-type: application/json' -d '{"messages":[{"role":"user","content":[{"text":"Hello"}]}]}'
```

`The key of agent is not valid for copilot.` Good.

## Step 3: The settings, from your terminal

```bash
pip install -r requirements.txt -q
export GATEWAY_FEATURES=/meridian/gateway/features GATEWAY_TABLE=...
python3 -m gateway eval mini-1 && python3 -m gateway eval mini-2
python3 -m gateway canary copilot mini-2 10
```

(If `Python 3.9` complains: `sudo dnf install -y python3.13`, then use `python3.13` in all these lines.)

Who changed what, and when? Parameter Store remembers it:

```bash
aws ssm get-parameter-history --name /meridian/gateway/features --query 'Parameters[].[Version,LastModifiedDate,LastModifiedUser]' --output table
```

This is your answer when Meera asks: "Who released the new model?"

## Step 4: The night exam, now

It runs every night at 02:30 Indian time. Do not wait for it:

```bash
aws lambda invoke --function-name $(aws cloudformation describe-stacks --stack-name meridian-gateway --query "Stacks[0].Outputs[?OutputKey=='FunctionName'].OutputValue" --output text) \
  --cli-binary-format raw-in-base64-out --payload '{"job": "watch"}' /dev/stdout
```

```text
{"checked": 2, "worse": []}
```

## Step 5: Connect the copilot (if it still runs from lab 5.5)

The last lines of `deploy.sh` show the command. After that the copilot has no permission of its own to use a model, only its key for the gateway. Ask it three questions and look at the dashboard. The numbers need some minutes.

## Step 6: Real models (if you like)

```bash
aws ssm delete-parameter --name /meridian/gateway/features
./aws/deploy.sh meridian-gateway Models=bedrock AlertEmail=you@example.com
```

Now `nova-micro` and `nova-lite` work, with a budget of 0.25 USD per day and feature. Let both take the exam. 40 questions cost less than one cent. How good are they compared to our pretend ones? And how does the copilot do in **its** exam?

## Clean up

```bash
../../tools/aws/stack.sh down meridian-gateway
aws ssm delete-parameters --names /meridian/gateway/features /meridian/gateway/keys/copilot /meridian/gateway/keys/agent /meridian/gateway/keys/summaries
unset GATEWAY_FEATURES GATEWAY_TABLE KEY
```

If the copilot was connected, deploy it again without `GatewayUrl`, or delete it, too.

## You are finished when

- [ ] a wrong key and a foreign key are refused
- [ ] you have seen in the history who changed the settings
- [ ] the night exam ran once

## If something does not work

| What you see | What to do |
|---|---|
| `No exam result yet` although you did it | Is `GATEWAY_TABLE` set in this terminal? Otherwise the result was saved locally |
| A changed setting has no effect | Each copy of the function reads it again after at most 20 seconds |
| `AccessDeniedException` with real models | See the model access step in lab 5.5, or run `python3 tools/aws/doctor.py --bedrock` |

> [!NOTE]
> We tested the template, the function and the script with simulated AWS services. They did not run in a real AWS account, and the dashboard was not looked at with real numbers.

Next: [the project](../project/README.md)
