# Lab 11.5: Back and forth

| | |
|---|---|
| **Time** | 2 hours |
| **Cost** | about 0.12 USD per hour, together with lab 11.4 |
| **AWS services** | The same as in lab 11.4 |
| **You need** | Meridian from lab 11.4, lessons 11.5 and 11.8 |
| **You learn** | That you can go back, that a server may die, and to clean up completely |

Harish sits next to you, with folded arms. "And now show me that it can go wrong."

## Step 1: A visitor who never sleeps

In a second terminal, for the whole lab:

```bash
URL=$(terraform -chdir=live output -raw url)
while sleep 1; do printf "%s %s\n" "$(date +%T)" "$(curl -s -m 5 -o /dev/null -w "%{http_code}" $URL/api/auth/me)"; done | tee knocks.txt | grep -v 401
```

It writes down each answer, but shows you only the ones that are not 401. Silence is good.

## Step 2: A second release

Change something you can see in the dashboard. Commit. `./release.sh`. Then look at the page, and:

```bash
./release.sh --list
```

## Step 3: Back

```bash
./release.sh THE-FIRST-NUMBER
```

How long does it take? Write it down: this is the number that Harish wants to know. No image was built, everything was still there.

## Step 4: A release that cannot work

Write this as the first line of `03-platform-backend/project/app/main.py`, below the description at the top:

```python
raise RuntimeError("Friday, 16:40")
```

Commit it with an honest message, and bring it out. Now wait. The server has four minutes of patience:

```text
Release … does not work: …
Going back to release … ...
Release … is running again. Nothing was lost.
```

And your visitor? Was there anything else than 401? If not: a completely broken release was on the server, and no customer noticed.

`git revert HEAD`. This, too, is a commit.

## Step 5: Throw the server away

First place an order in the dashboard or with the API (lab 3.1 shows how), and remember its number. Then breathe in:

```bash
cd live
terraform apply -replace=module.server.aws_instance.this
```

Read the plan. Is the database in it? It must not be.

Now measure how long the shop is away. `knocks.txt` knows it to the second. (Count with five to ten minutes.) Then look for your order.

> This is the honest number for Daniel: "If the server dies, we are away for N minutes, and lose no order." In Module 12 you work on it.

What is *not* there any more? Look at the notes of the agent. Why?

## Step 6: All passwords new

`secret_generation = 2` in `terraform.tfvars`, plan, apply. Then at once `./release.sh NUMBER` with the current number, because the programs read passwords only when they start. Until then, new connections to the database fail. Watch your visitor.

Can Priya still log in with the old password?

## Step 7: An alarm

Stop the server in the console, and drink a tea. Which mail comes? Which one does *not* come, although you had expected it? (Look at `treat_missing_data` in `modules/watch/main.tf`, and at who still visits the page.) Would you decide it like this for a client?

## You are finished when

- [ ] You have a time for "back", for "back by itself", and for "new server"
- [ ] Your order survived the death of the server
- [ ] You have written down what did not survive
- [ ] Everything is cleaned up, and `leftovers.py` agrees

## If something does not work

| What you see | What to do |
|---|---|
| `You changed files and did not commit them` | That is on purpose. Commit first |
| The new server does not come up | `/var/log/cloud-init-output.log`, with Session Manager |
| After new passwords: 503 | The release was not started again. `./release.sh NUMBER` |
| `destroy` hangs at the network | Something is still inside that Terraform does not know. `leftovers.py` shows it |

## Clean up

```bash
terraform -chdir=live destroy
aws ssm delete-parameter --name /meridian/live/current-release
python ../../tools/aws/leftovers.py
```

The second line removes the note that the *server* had written. Terraform does not know it.

If you do not go on with lab 11.6 this week, also delete the bucket of the state:

```bash
cd bootstrap
terraform apply -var delete_with_content=true && terraform destroy -var delete_with_content=true
```

Look into **Billing → Bills** tomorrow. It should be about half a dollar, paid from your credits.

Next: [Lab 11.6, The robot](lab-11-6-the-robot.md)
