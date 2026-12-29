# Lab 1.4: A database without an open door

| | |
|---|---|
| **Time** | 60 minutes |
| **Cost** | About 1 US cent. A `t3.micro` costs 0.0104 USD per hour, its disk 0.64 USD per month. New accounts pay it from their free credits |
| **AWS services** | EC2, Systems Manager, CloudFormation, IAM (all possible on the Free plan) |
| **You need** | An AWS account that is ready ([this page](../../00-start-here/03-aws-account.md)). Nothing on your own computer |
| **You learn** | To work on a server that nobody can reach from the internet |

> [!TIP]
> You want to spend nothing at all? Then skip this lab for now, and do it when you begin Module 11. [Why](../../00-start-here/03-aws-account.md#first-when-do-you-open-it)

Harish says: "No door from the internet, not for one minute." In this lab you build exactly that, and then you still work with the database.

PostgreSQL plays the part of SQL Server here, because SQL Server needs more memory than the smallest server has. The way through the network is the same.

## Step 1: Open CloudShell

Sign in to AWS with your own user (not the root user). Choose the region **N. Virginia (us-east-1)** at the top right. Then click on the terminal symbol `>_` in the bar at the top. A Linux terminal opens in your browser. It is free and already signed in as you.

```bash
git clone --depth 1 https://github.com/YOUR-NAME/YOUR-REPO.git code
cd code/fde-program/tools/aws
python3 -m pip install --user --quiet boto3
python3 doctor.py
```

`doctor.py` checks your account: who you are, which plan you have, if you have a budget. It only reads. Repair what it marks with `FIX` before you go on.

## Step 2: Build the server

```bash
./stack.sh up fde-m01 ../../01-fde-launchpad/project/secure-access/aws/private-db.yaml
```

This takes about two minutes. At the end you see a table with three outputs: `InstanceId`, `OpenAShell` and `OpenTheTunnel`. You can see them again at any time with `./stack.sh out fde-m01`.

While you wait, read [the template](../project/secure-access/aws/private-db.yaml). Look for the word `SecurityGroupIngress`, the list of doors for visitors. It is not there.

## Step 3: Prove that there is no door

In the console, open **EC2 → Instances → meridian-legacy-db → Security**. Under *Inbound rules* it says that there are none. The server has a public address, but it answers nobody:

```bash
IP=$(aws ec2 describe-instances --filters Name=tag:Name,Values=meridian-legacy-db Name=instance-state-name,Values=running \
     --query 'Reservations[0].Instances[0].PublicIpAddress' --output text)
timeout 5 bash -c "</dev/tcp/$IP/22"   && echo "port 22 is open"   || echo "port 22: no answer"
timeout 5 bash -c "</dev/tcp/$IP/5432" && echo "port 5432 is open" || echo "port 5432: no answer"
```

```text
port 22: no answer
port 5432: no answer
```

## Step 4: Go in anyway

Copy the command from the output `OpenAShell`. It looks like this:

```bash
aws ssm start-session --region us-east-1 --target i-0abc...
```

You are on the server. How is that possible without a door? A small program on the server, the *SSM agent*, called AWS from the inside. AWS sends your keys through this line. And it lets you in because your AWS user has the right to do it, not because you know a password.

```bash
sudo cat /root/ingest-password.txt      # copy this password, you need it in step 5
exit
```

`Target is not connected`? The server needs about two minutes after its start. Wait and try again.

## Step 5: Build a tunnel to the database

Copy the command from `OpenTheTunnel` and run it. It says `Waiting for connections...` and stays open. Port 15432 on your side is now connected with port 5432 of the database.

Open a **second** tab in CloudShell (Actions → New tab), and there:

```bash
psql --version || sudo dnf install -y postgresql16
psql "host=127.0.0.1 port=15432 dbname=meridian_legacy user=svc_meridian_ingest"
```

Paste the password. Then ask:

```sql
SELECT * FROM fde.v_customer LIMIT 3;
SELECT * FROM cust_mst LIMIT 3;
```

```text
 cust_id | city |   email_masked
---------+------+------------------
       1 | Pune | c***@example.com
       2 | Pune | c***@example.com
       3 | Pune | c***@example.com

ERROR:  permission denied for table cust_mst
```

Two walls, one behind the other: no way through the network, and behind it a login that sees only the view. Leave with `\q`. Stop the tunnel in the first tab with `Ctrl` and `C`.

## Step 6: Who was here?

In the console, open **Systems Manager → Session Manager → Session history**. You see who opened which session and when. With SSH keys that several people share, nobody can answer this question.

## Clean up: do this today

```bash
./stack.sh down fde-m01
python3 leftovers.py
```

`leftovers.py` looks for things that still cost money. It must not list anything from this lab.

## You are finished when

- [ ] you saw "no answer" from outside and data through the tunnel
- [ ] you can explain to Harish in two sentences why his firewall needs no new hole
- [ ] `leftovers.py` finds nothing

## If something does not work

| What you see | What to do |
|---|---|
| `SessionManagerPlugin is not found` | In CloudShell it is there. On your own computer you must install the *Session Manager plugin* |
| `Target is not connected` | Wait two minutes. If it stays, look at the log of the server: EC2 → Actions → Monitor and troubleshoot → Get system log |
| `InvalidParameterCombination ... free tier` | You changed the server type. On the Free plan only a few small types are allowed. Use `t3.micro` |
| `AccessDenied` for CloudFormation or IAM | Your user has too few rights. See [the account page](../../00-start-here/03-aws-account.md) |
| The stack says `ROLLBACK_COMPLETE` | `./stack.sh down fde-m01`, then look at the first red line in CloudFormation → Events |

> [!NOTE]
> We tested this template with checkers and with a simulated AWS, and the set-up script of the server in a container. Small texts in the console can look different in your account.
