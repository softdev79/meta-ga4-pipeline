# Lab 4.4: An address for Bhiwandi

| | |
|---|---|
| **Time** | 90 minutes, of that 15 for waiting |
| **Cost** | About 0.02 USD per hour for the small server of Module 3. S3 and CloudFront stay inside the free amount |
| **AWS services** | S3, CloudFront, EC2 (t3.micro), SQS, CloudFormation, all possible on the Free plan |
| **You need** | Lab 3.4, lesson 4.9, your own copy of this repository on GitHub |
| **You learn** | To publish a website with an API behind one HTTPS address |

> [!TIP]
> You want to spend nothing at all? Then skip this lab for now, and do it when you begin Module 11. [Why](../../00-start-here/03-aws-account.md#first-when-do-you-open-it)

At the end Arjun can open your page on the telephone.

![What you build](../images/cloudfront.png)

## Step 1: The backend

If the stack `meridian-backend` from [lab 3.4](../../03-platform-backend/labs/lab-3-4-a-queue-in-aws.md) is gone, build it again (step 1 there). Wait until the two programs are active.

## Step 2: Publish

In CloudShell, in the same region:

```bash
cd ~/code && git pull
cd $(dirname $(find . -path "*04-ops-dashboard/project/package.json"))
node --version                # 22 or newer
./aws/deploy.sh
```

```text
1/4  Looking for the Module 3 server
2/4  Building the files
3/4  Creating or updating the website (the first time takes about 5 minutes)
4/4  Uploading
Checking https://d1234abcd.cloudfront.net
  PASS  the page loads
  PASS  the API answers (401 means: please log in)
Open https://d1234abcd.cloudfront.net
```

While you wait, open [dashboard.yaml](../project/aws/dashboard.yaml) and find:

- why nobody can read the bucket directly
- which addresses may reach port 8000 of the server
- which part of the address decides if the answer comes from the bucket or from the server

## Step 3: Open it

The password was made up for this server. Read it in CloudShell:

```bash
aws ssm get-parameter --name /meridian/demo-password --with-decryption --query Parameter.Value --output text
```

Open the address on your computer **and** on your telephone, over the mobile network. Sign in as `arjun` on one and `sofia` on the other. Move an order on the telephone. How long does the computer need to show it?

## Step 4: Knock on the closed doors

```bash
BUCKET=$(aws cloudformation describe-stacks --stack-name meridian-dashboard --query "Stacks[0].Outputs[?OutputKey=='Bucket'].OutputValue" --output text)
URL=$(aws cloudformation describe-stacks --stack-name meridian-dashboard --query "Stacks[0].Outputs[?OutputKey=='Url'].OutputValue" --output text)
SERVER=$(aws ec2 describe-instances --filters Name=tag:Name,Values=meridian-backend Name=instance-state-name,Values=running \
  --query 'Reservations[0].Instances[0].PublicDnsName' --output text)

curl -s -o /dev/null -w "bucket directly: %{http_code}\n" https://$BUCKET.s3.amazonaws.com/index.html
curl -s -m 5 -o /dev/null -w "server directly: %{http_code}\n" http://$SERVER:8000/api/auth/me
curl -s -o /dev/null -w "over CloudFront: %{http_code}\n" $URL/index.html
```

You should see `403`, then `000` (no answer at all), then `200`. There is exactly one way in.

## Step 5: Fingerprints

```bash
curl -sI $URL/index.html | grep -i "cache-control\|content-security\|x-cache"
curl -s $URL/ | grep -o 'assets/[^"]*'
curl -sI $URL/$(curl -s $URL/ | grep -o 'assets/index[^"]*js') | grep -i "cache-control\|x-cache"
```

Now change something you can see, for example the title "Today at Meridian". Commit and push it, `git pull` in CloudShell, and run `./aws/deploy.sh` again. It is much faster now. Look at the name of the JavaScript file again. What has changed? Reload the page: is the change there **without** clearing the cache?

## Clean up: do this today

First the website, then the server, because the website has put a rule into the firewall of the server:

```bash
cd ~/code && cd $(dirname $(find . -path "*tools/aws/stack.sh"))
./stack.sh down meridian-dashboard       # five to ten minutes, CloudFront is slow
./stack.sh down meridian-backend
python3 leftovers.py
```

Do you go on with Modules 5 and 6 this week? Then you may **stop** the server instead (EC2 → Instance state → Stop). The website costs nothing. A stopped server costs only its disk, about 2 cents a day. After a start its address is new, so run `./aws/deploy.sh` again.

## You are finished when

- [ ] the page runs on your telephone, over HTTPS
- [ ] bucket and server do not answer when you go around CloudFront
- [ ] you have published a change, and it was visible at once
- [ ] everything is deleted or stopped, on purpose

## If something does not work

| What you see | What to do |
|---|---|
| `The server i-... is stopped` | Start it, wait two minutes, run the script again |
| `FAIL the API answered 504` | The program on the server is not running yet. Session Manager, `systemctl status meridian-api` |
| `FAIL the page answered 403` | The upload has just finished. Wait a minute and try again |
| `Vite requires Node.js version ...` | In CloudShell: `sudo dnf install -y nodejs22`, or build on your own computer with the AWS CLI |
| `No space left on device` in CloudShell | The home folder has 1 GB. Delete old `node_modules`, or clone into `/tmp` |
| `Your account must be verified` | A new account sometimes has to wait for CloudFront. Open a support case of the type *Account and billing*. It is free |

> [!NOTE]
> We tested the script and the template with a simulated AWS and with checkers, and the same arrangement (one address, files and API) with a local proxy. It did not run in a real AWS account. The texts of the script are real, times can be different.
