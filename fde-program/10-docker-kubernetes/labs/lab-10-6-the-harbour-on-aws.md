# Lab 10.6: The harbour on AWS

| | |
|---|---|
| **Time** | 2 hours |
| **Cost** | about 0.10 USD per hour from your credits. The server switches itself off after 4 hours |
| **AWS services** | EC2 (m7i-flex.large), Session Manager, Parameter Store |
| **You need** | An [AWS account](../../00-start-here/03-aws-account.md), your public copy of the repository, lab 10.3 |
| **You learn** | A real Kubernetes on a real server, without a single open port |

> [!TIP]
> You want to spend nothing at all? Then skip this lab for now, and do it when you begin Module 11. [Why](../../00-start-here/03-aws-account.md#first-when-do-you-open-it)

The large Kubernetes of AWS, EKS, costs 0.10 USD per hour for the control alone, and it is not part of the free offers. k3s on one server does the same for learning: the same files, the same commands. (In Module 11 there is an optional EKS sprint.)

## Step 1: Start it

In CloudShell:

```bash
cd ~/code && git pull
cd $(dirname $(find . -path "*tools/aws/stack.sh"))
./stack.sh up meridian-k3s ../../10-docker-kubernetes/project/aws/k3s.yaml \
  RepoUrl=https://github.com/YOUR-NAME/YOUR-REPO.git
```

Then the server builds five images and installs Kubernetes. Give it five to eight minutes. Is your account older than July 2025? Add `InstanceType=t3.medium` (about 0.04 USD per hour, not free).

## Step 2: Go in

**EC2 → Instances → meridian-k3s → Connect → Session Manager → Connect**, then:

```bash
sudo -i
ls /var/log/meridian-ready
kubectl -n meridian get pods
```

The same picture as on your laptop. Is `meridian-ready` missing? `tail -f /var/log/cloud-init-output.log`

## Step 3: See it

No port is open. You need a tunnel from your own computer, with the AWS CLI and the [Session Manager plugin](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-install-plugin.html). The complete command is in the outputs as `OpenTheTunnel`:

```bash
./stack.sh out meridian-k3s
```

Keep it open, and open http://localhost:8088. The password: `ReadThePassword`.

Without the plugin, look at it from inside: `curl -s http://127.0.0.1/ | head` on the server.

## Step 4: Break it in the cloud

```bash
cd $(dirname $(find /srv/code -path "*broken/broken.sh"))
URL=http://127.0.0.1 ./broken.sh break 0
```

You have five minutes.

## Step 5: Can a container become the server?

```bash
kubectl -n meridian exec deploy/api -- python -c \
 "import urllib.request as u; print(u.urlopen(u.Request('http://169.254.169.254/latest/api/token', method='PUT', headers={'X-aws-ec2-metadata-token-ttl-seconds':'60'}), timeout=3).read())"
```

`timed out`. Two things stop it: our network rules, and `HttpPutResponseHopLimit: 1`. Find both in the files.

## Step 6: It goes to sleep

After 4 hours it switches itself off. Then you only pay for the disk. `StartItAgain` in the outputs wakes it up, and after about a minute the shop is back, with its data. Try it.

## Clean up

```bash
./stack.sh down meridian-k3s
aws ssm delete-parameters --names /meridian/postgres-password /meridian/jwt-secret /meridian/webhook-secret /meridian/demo-password /meridian/swiftship-key /meridian/deskpoint-secret
python3 leftovers.py
```

## You are finished when

- [ ] `kubectl get pods` shows ten green lines on a server in the cloud
- [ ] you have found a surprise fault there
- [ ] the server came back with its data
- [ ] the stack is gone

## If something does not work

| What you see | What to do |
|---|---|
| `InvalidParameterCombination … not eligible for Free Tier` | Use `m7i-flex.large` or `c7i-flex.large`, these work with the Free plan |
| Session Manager is grey | Two or three minutes more |
| Pods are `Pending` | `kubectl describe node`: did you choose a smaller server? |
| `git clone` failed in the log | The repository must be public, and the address ends with `.git` |

> [!NOTE]
> We ran the start script of this server in a container (113 seconds on a quick machine) and checked the template with simulated AWS services. It did not run in a real AWS account.

Next: [the project](../project/README.md)
