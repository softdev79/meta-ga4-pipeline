# The workbench

*For everybody whose computer is too small, too old or locked by a company.*

This is a Linux computer in your AWS account, with Docker, Python, Node and Git on it. You reach it in the browser. No door is open to the internet, and it switches itself off when you forget it.

![The workbench](images/workbench.png)

## What does it cost?

| Type | Memory | Good for | Per hour, running | 40 hours a month |
|---|---|---|---|---|
| `t3.small` (default) | 2 GB | Modules 1 to 9, except the labs with SQL Server | 0.026 USD | 1.03 USD |
| `m7i-flex.large` | 8 GB | lab 1.3, Module 10, the rehearsal in Module 7 | 0.101 USD | 4.03 USD |

Plus the disk: 30 GB cost 2.40 USD per month, **also when the computer is off**. On the Free plan all this comes out of your credits. Both types are allowed there. (Prices of us-east-1, December 2026, with the public address.)

It eats into your 6 months, too: with the workbench you need an AWS account from the beginning ([way B](03-aws-account.md)).

## Build it

In [CloudShell](03-aws-account.md#step-5-the-first-terminal-in-the-cloud):

```bash
cd ~/code/fde-program/tools/aws
./stack.sh up fde-workbench ../../00-start-here/aws/workbench.yaml
```

After the table with the outputs, wait five more minutes: it is still installing.

## Go in

In the console: **EC2 → Instances → fde-workbench → Connect → Session Manager → Connect**. Then:

```bash
sudo su - ubuntu
ls /var/log/workbench-ready      # is it finished?
git clone https://github.com/YOUR-NAME/YOUR-REPO.git code
cd code/fde-program/tools/setup && ./check.sh
```

## See a web page from it

The dashboard of Module 4 runs on the workbench, at port 5173. But no door is open. So you dig a tunnel from *your* computer. For this it needs the AWS CLI and the [Session Manager plugin](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-install-plugin.html):

```bash
aws ssm start-session --target i-0123456789 \
  --document-name AWS-StartPortForwardingSession \
  --parameters portNumber=5173,localPortNumber=5173
```

Now `http://localhost:5173` on your computer shows the page from the workbench.

You may not install anything? Then use the parts in the terminal, and look at the pages with `curl`. Everything except Module 4 works like this.

## Bigger for one afternoon

```bash
./stack.sh up fde-workbench ../../00-start-here/aws/workbench.yaml InstanceType=m7i-flex.large
```

It restarts, your files stay. Afterwards back again with `InstanceType=t3.small`.

## Stop, start, away

It stops by itself after 45 minutes in which nobody is connected and nothing is working. `Start` in the outputs has the command to wake it.

At the very end: push your work to GitHub, then

```bash
./stack.sh down fde-workbench
python3 leftovers.py
```

> [!NOTE]
> The template was checked with a linter and in a simulated AWS, and its scripts in a container. We have not run it in a real account.

Next: [What all labs cost](05-free-tier-ledger.md)
