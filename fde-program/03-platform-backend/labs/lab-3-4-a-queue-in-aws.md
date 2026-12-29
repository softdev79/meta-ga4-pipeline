# Lab 3.4: A real queue, and a letter full of poison

| | |
|---|---|
| **Time** | 90 minutes |
| **Cost** | About 0.02 USD per hour for the small server and its address, paid from your free credits. SQS is free up to one million requests a month |
| **AWS services** | EC2 (t3.micro), SQS, Systems Manager, CloudWatch, CloudFormation, all possible on the Free plan |
| **You need** | An AWS account that is ready ([this page](../../00-start-here/03-aws-account.md)), your own copy of this repository on GitHub, lessons 3.6 and 3.9 |
| **You learn** | To run API and worker as two programs, and what happens when one of them breaks |

> [!TIP]
> You want to spend nothing at all? Then skip this lab for now, and do it when you begin Module 11. [Why](../../00-start-here/03-aws-account.md#first-when-do-you-open-it)

The backend runs on a small server with **no open door at all**. You reach it through AWS itself. Between the API and the worker there is a real queue.

## Step 1: Build it

Open CloudShell in **us-east-1**:

```bash
git clone --depth 1 https://github.com/YOUR-NAME/YOUR-REPO.git code && cd code
cd $(dirname $(find . -path "*tools/aws/stack.sh"))
./stack.sh up meridian-backend ../../03-platform-backend/project/aws/backend.yaml \
  RepoUrl=https://github.com/YOUR-NAME/YOUR-REPO.git
```

Is your branch not `main`? Then add `Branch=your-branch`. The stack needs about three minutes, and the server two or three more for installing.

While you wait, open [the template](../project/aws/backend.yaml) and find:

- the firewall `Firewall`: it has rules for the way **out**. Where are the ones for the way in?
- `maxReceiveCount: 5`
- the rights of the server: which three things may it do with the queue?

## Step 2: Go in

In the console: **EC2 → Instances →** choose `meridian-backend` **→ Connect → Session Manager → Connect**. A terminal opens in the browser. No key, no port 22.

```bash
sudo -i
ls /var/log/meridian-ready && systemctl is-active meridian-api meridian-worker
```

```text
/var/log/meridian-ready
active
active
```

If the first file is not there yet, wait a minute. `tail -f /var/log/cloud-init-output.log` shows the work.

## Step 3: An order on the real way

Still on the server:

```bash
set -a; . /etc/meridian.env; set +a
APP=$(systemctl show -p WorkingDirectory --value meridian-api); cd $APP
TOKEN=$(curl -s localhost:8000/api/auth/login -H 'Content-Type: application/json' \
  -d "{\"username\":\"priya\",\"password\":\"$MERIDIAN_DEMO_PASSWORD\"}" | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')
order() { curl -s localhost:8000/api/orders -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -H "Idempotency-Key: lab-$RANDOM$RANDOM" -d '{"customer_id":1,"payment_method":"upi","lines":[{"sku":"MR-KIT-0058","quantity":1}]}' | cut -c1-60; echo; }
order
journalctl -u meridian-worker -n 3 --no-pager
```

In the log of the **worker** you find `"msg": "event handled"`, `"type": "order.placed"`. The API wrote the event into its table, the relay put it into the queue, and another program took it out.

The password is not in the code and not in the template. Look at `/etc/meridian.env`: who may read this file? (`ls -l`)

## Step 4: The worker is broken

```bash
systemctl stop meridian-worker
order; order; order
```

The customers notice nothing. Now look at the queue. In the console: **SQS →** the queue with `Events` in its name. *Messages available* shows 3 (after some seconds).

```bash
systemctl start meridian-worker
journalctl -u meridian-worker -n 5 --no-pager
```

All three are done within a second or two.

## Step 5: Poison

A message that nobody can read. In CloudShell:

```bash
QUEUE=$(aws cloudformation describe-stacks --stack-name meridian-backend --query "Stacks[0].Outputs[?OutputKey=='EventQueue'].OutputValue" --output text)
aws sqs send-message --queue-url $QUEUE --message-body "I am not JSON"
```

On the server: `journalctl -u meridian-worker -f`. You see `event failed`. After 60 seconds again. And again. Place an order in between: it is worked on normally. After five tries (about five minutes) it gets quiet. The message is now in the **dead-letter queue**. Find it in the console and read it: *Send and receive messages → Poll for messages*.

**Question.** After some minutes the alarm in CloudWatch turns red. What must a person do, and in which order?

## Clean up: do this today

```bash
./stack.sh down meridian-backend
python3 leftovers.py
```

The three secrets in Parameter Store are kept on purpose, because Modules 5 and 6 can use them. They cost nothing. To delete them too:

```bash
aws ssm delete-parameters --names /meridian/jwt-secret /meridian/webhook-secret /meridian/demo-password
```

## You are finished when

- [ ] three orders waited in the queue while the worker was off, and none was lost
- [ ] the poison is in its own drawer, and other orders went on
- [ ] the stack is deleted and `leftovers.py` finds no server

## If something does not work

| What you see | What to do |
|---|---|
| *Session Manager* is grey | The server needs two or three minutes until it has reported. Reload the page |
| `meridian-ready` does not appear | `tail -50 /var/log/cloud-init-output.log`. Usually `RepoUrl` or `Branch` is wrong, or the repository is private |
| `InvalidParameterCombination` | Your account does not allow this server type. On the Free plan `t3.micro` and `t3.small` are fine, in older accounts take `t3.micro` |
| `out_of_stock` | Take another product, see lab 3.1 |

**Answer.** Read the message and find out why it failed. Repair the cause, here the sender. Then send it back into the main queue (*Start DLQ redrive*), or delete it if it is rubbish, as this one is.

> [!NOTE]
> The code of the queue was tested with a simulated SQS, and the template with checkers. We did not run this lab in a real AWS account, so times and small texts can be different.
