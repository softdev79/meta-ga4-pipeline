# Lab 11.4: Meridian goes live

| | |
|---|---|
| **Time** | 3 hours, half of it waiting |
| **Cost** | about 0.12 USD per hour from your credits. The server switches itself off after 4 hours, the database does not! |
| **AWS services** | VPC, EC2, RDS, ECR, S3, CloudFront, Parameter Store, CloudWatch, SNS, Budgets |
| **You need** | Lab 11.3, Docker, [kubectl](https://kubernetes.io/docs/tasks/tools/), your own copy of the repository |
| **You learn** | To bring a complete system onto AWS, with one command for the house and one for the program |

Read the whole lab first, and begin only when you have four hours. Do labs 11.4 and 11.5 on the same day.

> [!NOTE]
> The files were tested piece by piece: Terraform with a pretend AWS, the server with its boot and release scripts in a container, with a real PostgreSQL and a real Valkey. The whole on a real account was not tested by us. If you find something, write it down. That is exactly what an FDE does.

## Step 1: Your settings

```bash
cd live
cp terraform.tfvars.example terraform.tfvars
```

Write your e-mail address into it. Is your account older than July 2025? Then also `server_type = "t3.medium"`. Git ignores this file.

```bash
aws login --region us-east-1 && aws sts get-caller-identity
terraform init -backend-config=backend.hcl
terraform plan -out=today.tfplan
```

Read the last line, and then the addresses of all things (`terraform show today.tfplan | grep "will be created"`). Find in it: two zones, no NAT gateway, the four alarms.

## Step 2: Build

```bash
terraform apply today.tfplan
```

With `-out`, exactly the plan is built that you have read, and no other. It takes **10 to 20 minutes**. The database and CloudFront are slow. In the meantime, **click on "Confirm subscription" in the mail from AWS.** Otherwise no alarm will ever reach you.

```bash
terraform output url
```

Open it. An error page. Right! The house stands, but nobody lives in it.

## Step 3: Look into the house

```bash
aws ssm describe-instance-information --query "InstanceInformationList[].[InstanceId, PingStatus]" --output text
```

`Online`? Then in the console: **EC2 → Instances → meridian-live → Connect → Session Manager → Connect**.

```bash
sudo ls /var/log/meridian-ready
sudo tail -3 /var/log/cloud-init-output.log
```

Now check three doors from your own computer. All three must **fail**:

```bash
SERVER=$(aws ec2 describe-instances --filters Name=tag:Name,Values=meridian-live Name=instance-state-name,Values=running --query "Reservations[0].Instances[0].PublicIpAddress" --output text)
curl -m 5 http://$SERVER/
curl -m 5 http://$SERVER:6443/
curl -m 5 telnet://$(aws rds describe-db-instances --db-instance-identifier meridian-live --query "DBInstances[0].Endpoint.Address" --output text):5432
```

## Step 4: The first release

Everything must be committed, because the release gets the number of the commit.

```bash
cd ..
./release.sh
```

It builds five images, sends them, and starts them on the server. The first time takes 10 to 20 minutes, depending on your line.

```text
The images are in the registry.
The server is bringing out release 3fd25fb2c1 ...
Release 3fd25fb2c1 is running, after … s.
```

## Step 5: Look at it

```bash
$(terraform -chdir=live output -raw read_the_password)
terraform -chdir=live output -raw url
```

Log in as `priya`. From your phone, too! Look at the lock in the address bar. Who signed the certificate?

Then with your eyes on the headers:

```bash
URL=$(terraform -chdir=live output -raw url)
curl -sI $URL | grep -iE "x-cache|strict|content-security"
curl -s -o /dev/null -w "%{http_code}\n" $URL/api/auth/me
curl -s -o /dev/null -w "%{http_code}\n" ${URL/https/http}/api/auth/me
```

The second one says 401 (please log in), the third one 403. Why does the third one not simply go on to `https`? (Lesson 11.6.)

## Step 6: Is it kept?

```bash
FILE=$(curl -s $URL/ | grep -o "/assets/[^\"]*js" | head -1)
for i in 1 2 3; do curl -sI $URL$FILE | grep -i x-cache; done
curl -sI $URL/api/auth/me | grep -i x-cache
```

`Hit from cloudfront` for the file, sooner or later. Never for `/api`. If you ever see a Hit there, stop everything.

## Step 7: Switch the notepad on

In `terraform.tfvars`: `cache = true`. Plan, read, apply (some minutes). Then bring out the same release again, so that the backend hears of it: `./release.sh NUMBER`.

## You are finished when

- [ ] The website runs on your phone, with `https`
- [ ] The three doors are closed
- [ ] You have confirmed the mail for the alarms
- [ ] Files are kept, `/api` never
- [ ] You can say what each of the nine modules is good for

## If something does not work

| What you see | What to do |
|---|---|
| `InvalidParameterCombination … not eligible for Free Tier` | This type of server does not exist on your plan. `m7i-flex.large` or `c7i-flex.large` |
| RDS complains about the backup days | `backup_days = 1` |
| `EntityAlreadyExists … oidc-provider` | Your account knows GitHub already. Put its ARN into `github_provider_arn` |
| `No answer from the server` | It has gone to sleep. `terraform output start_the_server_again` |
| `Release … does not work` | The message names the reason and shows the pods. Then the three commands from lesson 10.10, on the server |
| `504` in the browser | The server is asleep, or the release is not there yet |

## Clean up

Go straight on with lab 11.5. If you have to stop today: clean up as described at the end of lab 11.5. **The database and the address cost money, also when the server sleeps.**

Next: [Lab 11.5, Back and forth](lab-11-5-back-and-forth.md)
