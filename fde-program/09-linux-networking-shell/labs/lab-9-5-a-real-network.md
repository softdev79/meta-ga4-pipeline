# Lab 9.5: A real network

| | |
|---|---|
| **Time** | 2.5 hours |
| **Cost** | about 0.03 USD per hour from your credits |
| **AWS services** | VPC, EC2 (2 × t3.micro), Session Manager, S3, SNS, CloudWatch Logs |
| **You need** | An [AWS account](../../00-start-here/03-aws-account.md), your copy of this repository on GitHub as a public one, labs 9.3 and 9.4 |
| **You learn** | Public and private subnets, your own NAT router, servers without any open door, backups that a thief cannot delete |

> [!TIP]
> You want to spend nothing at all? Then skip this lab for now, and do it when you begin Module 11. [Why](../../00-start-here/03-aws-account.md#first-when-do-you-open-it)

![What you build](../images/aws.png)

The usual thing would be a NAT gateway: 0.045 USD per hour, about 33 USD per month, plus each gigabyte. Our router is a small Linux server that does the same for about a third of that, and here you can look inside. For a large company the gateway is right: nobody has to look after it.

## Step 1: Build it

In CloudShell:

```bash
cd ~/code && git pull
cd $(dirname $(find . -path "*tools/aws/stack.sh"))
./stack.sh up meridian-network ../../09-linux-networking-shell/project/aws/network.yaml \
  RepoUrl=https://github.com/YOUR-NAME/YOUR-REPO.git AlertEmail=you@example.com
```

If your work is on another branch, add `Branch=NAME`. Confirm the mail from AWS (look in the spam folder, too). Then wait about four minutes until both servers have set themselves up.

## Step 2: A terminal without a door

In the console: **EC2 → Instances → `meridian-private` → Connect → Session Manager → Connect**.

```bash
ls -l /var/log/meridian-ready          # there? Then it has finished
ip -br -4 addr
ip route
sudo ss -tlnp
```

It has no public address, and nobody listens. Still you have a terminal. How? The server itself has called AWS from inside.

```bash
curl -s https://checkip.amazonaws.com
```

Whose address is this? Compare it with `RouterPublicAddress` from step 1.

## Step 3: Look into the router

Open a session on `meridian-router`, too:

```bash
sysctl net.ipv4.ip_forward
sudo nft list table ip router
```

```text
ip saddr 10.20.0.0/16 oifname "…" masquerade
```

The same two things as in lab 9.3. A NAT gateway for 33 dollars is not magic.

## Step 4: Cut the way

In the console: **VPC → Route tables → private → Routes**. There is the line `0.0.0.0/0`. In CloudShell delete it (the ID is in the outputs as `PrivateRouteTable`):

```bash
aws ec2 delete-route --route-table-id rtb-... --destination-cidr-block 0.0.0.0/0
```

On the private server: `curl -m 5 https://checkip.amazonaws.com`. "Refused" or "timed out"? What happens to your session after a minute?

But S3 still works, since it has its own way (`WayToS3`). Bring the route back:

```bash
aws ec2 create-route --route-table-id rtb-... --destination-cidr-block 0.0.0.0/0 --instance-id i-ROUTER
```

## Step 5: The thief

On the private server:

```bash
sudo systemctl start meridian-backup && sudo journalctl -u meridian-backup -o cat | tail -3
B=$(sudo grep -oh 's3://[^/ ]*' /etc/meridian-ops.env)
aws s3 ls $B/shop/
aws s3 rm $B/shop/anything
```

The backup is written. Then you are the thief with all rights on this server: `AccessDenied`, twice. You cannot read, list or delete. Find the lines in `aws/network.yaml` that make it so.

And how do *you* get it back? From CloudShell, with your own rights: `aws s3 ls s3://meridian-backups-.../shop/`, copy it, and restore it with `backup.sh restore`.

## Step 6: The alarm

```bash
sudo mv /srv/shop/shop.db /srv/shop/gone.db
sudo systemctl start meridian-backup
```

A minute later you have a mail with the last lines of the log. Put the database back.

## Step 7: The diary of the network

In the console: **CloudWatch → Log groups →** the group from `FlowLogGroup` **→ Logs Insights**:

```text
filter action = "REJECT" | stats count(*) as tries by srcAddr, dstPort | sort tries desc | limit 20
```

After an hour on the internet: who has knocked at the router, and at which doors? You did not tell anybody that it exists.

## Clean up

```bash
./stack.sh down meridian-network
python3 leftovers.py
```

Deleting takes some minutes. The backups are deleted, too.

## You are finished when

- [ ] you had a terminal on a server without an open port
- [ ] you can explain why the private server appears with the address of the router
- [ ] the thief could not delete a backup
- [ ] the stack is gone

## If something does not work

| What you see | What to do |
|---|---|
| Session Manager is grey | Wait three or four minutes. The private one needs the router first |
| `/var/log/meridian-ready` is missing | `sudo tail -50 /var/log/cloud-init-output.log`. Mostly the address of the repository is wrong, or it is not public |
| No mail | You have not confirmed the subscription |
| `Unsupported` when starting an instance | This zone has no t3.micro. Choose `InstanceType=t3.small`, or another region |

> [!NOTE]
> We tested the start scripts of both servers on Amazon Linux 2023 in containers, and the template with simulated AWS services. It did not run in a real AWS account.

Next: [the project](../project/README.md)
