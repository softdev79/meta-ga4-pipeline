# Lab 12.6: Beside, never over

| | |
|---|---|
| **Time** | 90 minutes, half of it waiting |
| **Cost** | about 0.05 USD, plus Meridian from Module 11 while it runs (0.12 USD per hour) |
| **AWS services** | RDS, together with the stack of Module 11 |
| **You need** | Meridian live from [lab 11.4](../../11-aws-terraform/labs/lab-11-4-meridian-goes-live.md), lesson 12.4 |
| **You learn** | Your real RTO. With a clock, not with a feeling |

> [!NOTE]
> The program was tested with a pretend RDS, not with a real account. Nobody can tell you how long *your* restore takes. That is exactly the point.

No live system at the moment? Then read this lab, do step 1 on paper, and come back when you have time for an afternoon. Do not skip it before the project.

## Step 1: A guess

Write down before you start: how many minutes will it take until the restored database answers? How many orders will be missing? Put the paper under your cup.

## Step 2: What could we bring back?

Place two or three orders in the shop, five minutes apart. Then:

```bash
cd fde-program/12-reliability-ha-dr/project/restore-drill
aws login --region us-east-1
python restore_drill.py plan
```

It tells you which database, whether there is a second copy, and until which second you can go back. Usually that is about five minutes ago. **This is your RPO against mistakes.** Write it down.

## Step 3: The restore

```bash
python restore_drill.py run --minutes-ago 15
```

A second database, `meridian-restore-drill`, is made next to the first one. The first one is not touched, and the shop stays open. Watch the status: `creating`, `backing-up`, `available`. Drink your tea, and look under the cup.

(If you close the terminal, `python restore_drill.py status` goes on.)

## Step 4: Compare

At the end the program prints a command. Open a shell on the server (`terraform output -raw open_a_shell` in `11-aws-terraform/project/live`), and run it there. You see both databases, with the number of orders and the newest one.

Which orders are missing, and why exactly these?

Now the question of the chief: "Good, and how do these orders get into the live database?" You did it in lab 12.3 with a temporary table. Write down the steps for here. You do not have to do them.

## Step 5: What would really happen?

A restored database is not yet an open shop. Add up:

| Step | Minutes |
|---|---|
| Somebody notices | |
| Somebody decides: "We restore" | |
| The restore | |
| New address into Parameter Store, `./release.sh` again | |
| Look whether everything is right | |
| **RTO** | |

The restore itself is often less than half. Which line can you make shorter without paying anything?

## Step 6: Do it again, differently

What if not only the database is gone, but the whole region? Look at the [plan template](../templates/dr-plan.md), section "The region". List what must already lie in the other region *before* the bad day. (Hint: three things from Module 11 live only in us-east-1.)

## You are finished when

- [ ] A measured time, with a date
- [ ] You can say how many minutes of orders are lost in the worst case
- [ ] The table from step 5 is filled in
- [ ] The second database has been deleted

## If something does not work

| What you see | What to do |
|---|---|
| `The newest moment that can be brought back is …` | You asked for a moment that is too fresh. The program tells you the right number |
| `Backups are switched OFF` | `backup_days = 1` in `terraform.tfvars`, `terraform apply`, then wait for the first backup |
| `InstanceQuotaExceeded` or something about the free plan | Only one database is allowed there. Then do steps 1, 2, 5 and 6 |
| The new database does not answer on the server | Security group. The program copies it from the original. Compare both in the console |

## Clean up

```bash
python restore_drill.py clean
```

It deletes only what is called `meridian-restore-drill`. Then Meridian itself, if you do not need it any more today: lab 11.5, "Clean up". And `leftovers.py`.

Next: [the project, The worst day](../project/README.md)
