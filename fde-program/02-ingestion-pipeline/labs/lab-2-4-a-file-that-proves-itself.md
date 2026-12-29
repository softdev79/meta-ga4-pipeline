# Lab 2.4: A file that proves itself

| | |
|---|---|
| **Time** | 60 minutes |
| **Cost** | 0 USD. S3, Lambda, SNS and the scheduler stay far inside their free amounts (less than 1 MB of files, about ten starts) |
| **AWS services** | S3, Lambda, SNS, EventBridge Scheduler, CloudWatch, CloudFormation (all possible on the Free plan) |
| **You need** | An AWS account that is ready ([this page](../../00-start-here/03-aws-account.md)), an e-mail address, lab 2.1 and lesson 2.9 |
| **You learn** | To receive files that you do not trust, and to notice when nothing comes |

> [!TIP]
> You want to spend nothing at all? Then skip this lab for now, and do it when you begin Module 11. [Why](../../00-start-here/03-aws-account.md#first-when-do-you-open-it)

The clean data has to travel to the cloud every night. You build the place where it arrives, somebody who counts again, and an alarm clock.

## Step 1: Open CloudShell and get the program

Sign in to AWS with your own user, choose the region **N. Virginia (us-east-1)**, and open the terminal `>_` in the bar at the top.

```bash
git clone --depth 1 https://github.com/YOUR-NAME/YOUR-REPO.git code
cd code/fde-program
python3 --version
```

You need Python 3.11 or newer. If CloudShell shows an older one, look at the table at the end of this page.

```bash
python3 -m venv ~/m2 && source ~/m2/bin/activate
pip install --quiet -e "02-ingestion-pipeline/project[aws]"
python 01-fde-launchpad/project/legacy-db/make_legacy.py
```

## Step 2: Build the landing place

Put your own e-mail address in:

```bash
cd tools/aws
./stack.sh up fde-m02 ../../02-ingestion-pipeline/project/aws/landing.yaml AlertEmail=you@example.com
```

After about two minutes you see the outputs: `Bucket`, `UploadTonight`, `ReadTheReports`, `RunTheMorningCheckNow`.

> [!IMPORTANT]
> Look into your mailbox now. There is a message from AWS with the subject *Subscription Confirmation*. Click on the link in it. Without this click you will never get an alarm.

While you wait, open [the template](../project/aws/landing.yaml) and find these three things:

- the four lines that keep the bucket private (`PublicAccessBlockConfiguration`)
- the filter that wakes the function only for files that end in `.manifest.json`
- the rights of the function. What may it read? Where may it write?

## Step 3: Send the first night

Copy the command from the output `UploadTonight`. It looks like this:

```bash
cd ../../02-ingestion-pipeline/project
python -m meridian_ingest export --bucket meridian-landing-123456789012-us-east-1
```

```text
customers: 2020 rows, 17,400 bytes, sha256 6f74a317d02b...
  uploaded s3://meridian-landing-.../landing/customers/dt=2026-12-07/customers.ndjson.gz
  uploaded s3://meridian-landing-.../landing/customers/dt=2026-12-07/customers.manifest.json
...
orders: 12000 rows, 673,943 bytes, sha256 70d3357614fe...
```

Look at the order: data first, manifest last. After a few seconds, read the reports with the command from `ReadTheReports`:

```text
{"manifest": "landing/orders/dt=2026-12-07/orders.manifest.json", "ok": true, "rows": 12000, "bytes": 673943, "problems": []}
```

Somebody who did not write the file has counted it again, and the numbers are the same.

## Step 4: Break it

Now you play the bad line. Replace the file of the orders with a broken one, and send the old manifest again:

```bash
BUCKET=meridian-landing-123456789012-us-east-1        # your bucket
DAY=$(date +%F)
head -c 100000 exports/orders.ndjson.gz > half.gz      # only the first part arrives
aws s3 cp half.gz s3://$BUCKET/landing/orders/dt=$DAY/orders.ndjson.gz
aws s3 cp exports/orders.manifest.json s3://$BUCKET/landing/orders/dt=$DAY/
```

After a few seconds you get an e-mail:

```text
Meridian export rejected

landing/orders/dt=2026-12-07/orders.manifest.json
- checksum is different, so the file changed on the way
```

**Question 1.** Why did nothing happen after the first of the two uploads?

## Step 5: The sound of nothing

Delete one file, and ask the alarm clock now, not tomorrow at 06:30:

```bash
aws s3 rm s3://$BUCKET/landing/stock/dt=$DAY/ --recursive
```

Then copy the command from the output `RunTheMorningCheckNow`:

```text
{"day": "2026-12-07", "missing": ["stock"]}
```

And in your mailbox: *Meridian export missing. No export for 2026-12-07: stock.*

This is the alarm that Arjun needed on the Monday after the bad Sunday. No program had an error. Something simply was not there.

> [!TIP]
> Between midnight and half past five in India, the date in India is already one day ahead of the date in CloudShell, which uses UTC. If the check says that all four files are missing, this is the reason. Time zones find you everywhere.

## Step 6: Look at the function

In the console, open **Lambda → Functions** and choose the one whose name contains `Checker`. Under *Monitor* you see how often it ran and how long: some hundred milliseconds. Under *View CloudWatch logs* you find the reports as JSON lines.

**Question 2.** How much would this cost for a real company with four files each night? Look at the free amount: one million starts per month.

## Clean up: do this today

```bash
cd ../../tools/aws
./stack.sh down fde-m02
python3 leftovers.py
```

`down` empties the bucket first, then deletes everything. `leftovers.py` must not find anything from this lab. If it needs a package: `pip install boto3`.

## You are finished when

- [ ] you have a report with `"ok": true` and an e-mail about a broken file
- [ ] you got an e-mail because of a file that was **not** there
- [ ] you can say in one sentence why the manifest is sent last
- [ ] `leftovers.py` finds nothing

## If something does not work

| What you see | What to do |
|---|---|
| No e-mail arrives | Look into the spam folder for *Subscription Confirmation*. In the console: SNS → Subscriptions. The state must be *Confirmed* |
| `requires a different Python: 3.9` | Your CloudShell has an older Python. Try `python3.11 -m venv ~/m2`, after `sudo dnf install -y python3.11`. Or do step 3 on your own computer, with the AWS command line signed in |
| `NoCredentialsError` | You are not in CloudShell, or your sign-in has expired. `aws sts get-caller-identity` shows who you are |
| `BucketAlreadyOwnedByYou` or `ROLLBACK_COMPLETE` | A bucket from an earlier try exists. `./stack.sh down fde-m02`, then begin with step 2 |
| The report does not come | Wait ten seconds. Then look into the log of the function (step 6) |

**Answer to question 1.** The function is woken only by files that end in `.manifest.json`. The data file alone wakes nobody. That is the plan: the manifest means "everything is there, please check".

**Answer to question 2.** About 150 starts each month, of one million that are free. It costs nothing, and it replaces a person who would have to look every morning.

> [!NOTE]
> We tested the function and all its messages with a simulated AWS, and the template with checkers. In your account, times and small texts can be different.
