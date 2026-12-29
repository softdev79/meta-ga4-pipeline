# Lab 7.5: A wave on AWS

| | |
|---|---|
| **Time** | 75 minutes |
| **Cost** | 0 (a few thousand messages. One million are free each month) |
| **AWS services** | SQS, Lambda, DynamoDB, CloudWatch, SNS, CloudFormation |
| **You need** | An [AWS account](../../00-start-here/03-aws-account.md), lesson 7.4 |
| **You learn** | A queue that nobody has to look after, and what to do with broken orders |

> [!TIP]
> You want to spend nothing at all? Then skip this lab for now, and do it when you begin Module 11. [Why](../../00-start-here/03-aws-account.md#first-when-do-you-open-it)

![What you build](../images/aws.png)

No server is needed, also not the one from Module 3.

## Step 1: Build it

In CloudShell:

```bash
cd ~/code && git pull
cd $(dirname $(find . -path "*07-system-design/project/burst.py"))
../../tools/aws/stack.sh up meridian-burst aws/burst.yaml AlertEmail=you@example.com
```

Use your own address, and click *Confirm subscription* in the mail.

Two workers at most, and each order takes 0.2 seconds. So about 10 orders per second. **This limit is on purpose.** It protects what stands behind, for example a payment partner who allows only so much.

## Step 2: The wave

```bash
python3 burst.py send --orders 1000 --seconds 20 && python3 burst.py watch
```

50 orders per second into a kitchen that can do 10:

```text
Sent 1,000 messages in 20 seconds.
   0 s  ######################################## 801 waiting, 20 in work
   5 s  #####################################    748 waiting, 20 in work
  ...
 100 s                                           0 waiting, 0 in work
The queue is empty.
```

(The picture shows the form. Your numbers will differ. SQS itself calls them *approximate*.)

How long does it take until it is empty? Calculate first: 1,000 orders, 10 per second.

```bash
python3 burst.py check
```

```text
PASS  1,000 of 1,000 orders are saved
PASS  no order exists twice, because the ticket is the key of the table (1,000 rows)
```

## Step 3: Everything twice

```bash
python3 burst.py send --orders 300 --seconds 10 --twice && python3 burst.py watch && python3 burst.py check
```

600 messages, 300 new rows. Open `aws/burst.yaml` and find the line in the worker that makes this safe. What would be different with a payment partner instead of a table?

## Step 4: The poisoned order

```bash
python3 burst.py poison
```

An order with a negative total. Get a cup of tea. After three attempts, about six minutes, it is in the box for special cases, and you get an e-mail. Then:

```bash
python3 burst.py failed
```

```text
{"ticket": "broken-3fa91c", "total_paise": -5}
```

Look into the log of the worker (*Lambda*, *Monitor*, *View CloudWatch logs*). Does the message help you? Then put it back with `python3 burst.py again`. It will come back, of course, since you repaired nothing. When does this command make sense?

## Step 5: More hands

```bash
../../tools/aws/stack.sh up meridian-burst aws/burst.yaml AlertEmail=you@example.com Workers=10
python3 burst.py send --orders 1000 --seconds 20 && python3 burst.py watch
```

How much faster is it? Is it five times? What limits it now?

## Clean up

```bash
../../tools/aws/stack.sh down meridian-burst
```

## You are finished when

- [ ] 1,000 orders went through a door that is much too small, and none was lost
- [ ] an e-mail told you about a broken order
- [ ] you can say when you would raise the number of workers, and when not

## If something does not work

| What you see | What to do |
|---|---|
| `Could not connect to the endpoint` or no region | `export AWS_DEFAULT_REGION=us-east-1` |
| `check` says FAIL | Is the queue empty? `watch` shows it. Otherwise look with `failed` |
| The poisoned order does not arrive | Each attempt needs two minutes. Wait eight |
| No e-mail | Did you click *Confirm subscription*? |

> [!NOTE]
> We tested the template, the worker and the program with simulated AWS services. They did not run in a real AWS account, so the numbers in step 2 are calculated.

Next: [the project](../project/README.md)
