# Lab 13.3: Who has a key?

| | |
|---|---|
| **Time** | 90 minutes |
| **Cost** | 0 to 0.05 USD for the traces in S3 |
| **AWS services** | IAM, CloudTrail, S3 settings. Part A needs no account |
| **You need** | Lesson 13.3. For part B: your account, AWS CLI 2.32 or newer with `aws login` |
| **You learn** | To see who can do what in an account, and to close the six most frequent doors |

> [!NOTE]
> We tested the tool against a pretend AWS (moto), not against a real account. It only reads. It never changes anything.

## Part A: A messy account, pretended

### Step 1: The report

```bash
cd fde-program/13-security-incident-response/project/aws-audit
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt "moto[all]"
python aws_audit.py --practice
```

You see 18 findings: `11 high, 6 medium, 1 low`.

### Step 2: Your order

You have one hour, and you can repair five of them. Which ones, and in which order? Write it down before you open the box.

<details>
<summary>Our order</summary>

1. The bucket that everybody can read. It is happening *now*.
2. The role `old-agency`: everybody may become it, and it may do everything. That is the key to the house under the mat.
3. The release role for every repository on GitHub. The same thing, but a bit harder to find.
4. The database with a public address and the open port 5432. Together they are one door.
5. Root without a second factor. Two minutes of work.

The missing trail is only "medium" because it does not let anybody in. But do it on the same day: without it you never learn who was in the bucket.

</details>

### Step 3: Read one check

Open `aws_audit.py` and find the check for the GitHub role. How does it notice the star? Then add a tenth area of your own, for example "access keys older than 90 days", if you do not find it there. `test_aws_audit.py` shows how to test it without an account.

## Part B: Your own account

### Step 4: Look

```bash
aws login
python aws_audit.py --all-regions
```

This needs one or two minutes. Even a small lab account usually has some findings. Do not be ashamed. Write down the date and the last line.

### Step 5: Close

In the order of the list. The most frequent ones:

- **Root without a second factor:** log in as root → your name at the top right → *Security credentials* → *Assign MFA device*.
- **Buckets:** S3 → *Block Public Access settings for this account* → all four on. (Our dashboard is not affected, CloudFront reads the bucket privately.)
- **Disks:** once for each region in which you work:

  ```bash
  aws ec2 enable-ebs-encryption-by-default
  ```

- **Traces:** CloudTrail → *Create trail* → for all regions, a new bucket, only *Management events*. The first copy of these is free. "Data events" cost money: leave them off in your lab account.
- **Old keys:** IAM → *Users* → each one with an access key: when was it used last? *Deactivate*, wait a week, delete.

### Step 6: Look again

```bash
python aws_audit.py --all-regions
```

Keep both outputs, before and after. For Meera, this is worth more than ten slides.

## You are finished when

- [ ] You have an order for the messy account, with reasons
- [ ] Your own account has no HIGH any more
- [ ] Before and after are saved with a date

## If something does not work

| What you see | What to do |
|---|---|
| `Unable to locate credentials` | `aws login`, then again. If the message speaks of `crt`: `pip install "boto3[crt]"` |
| `AccessDenied` for one area | You do not have the right to read there. That is an answer, too. Do it with a user who may |
| `No budget` although you have one | It must be a budget of the type "cost" in this same account |

## Clean up

Leave everything as it is. For once, this lab is not deleted. Only the trail costs a few cents a month for S3. If you stop using the account, delete the trail and empty its bucket.

Next: [Lab 13.4, Show me your passport](lab-13-4-show-me-your-passport.md)
