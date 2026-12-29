# Lab 11.2: The whole house, only pretended

| | |
|---|---|
| **Time** | 2 hours |
| **Cost** | 0 |
| **AWS services** | none (pretended: about twenty) |
| **You need** | Lab 11.1, lessons 11.3 to 11.7 |
| **You learn** | To read a large project, and tests that catch expensive mistakes |

Before you build for money, you build for nothing.

## Step 1: Find your way

Open `project/live/main.tf`. It is one page. Each `module` is a folder with one job. Draw them on paper as boxes, with an arrow wherever one uses something of another. Compare:

![What belongs to what](../images/architecture.png)

## Step 2: Check everything

```bash
./check.sh
```

```text
ok    all files are neatly formatted (if not: terraform fmt -recursive .)
ok    first-steps is valid
ok    bootstrap is valid
ok    live is valid
ok    eks-sprint is valid
ok    modules/database: Success! 3 passed, 0 failed.
ok    modules/network: Success! 2 passed, 0 failed.
ok    modules/pipeline: Success! 3 passed, 0 failed.
ok    modules/server: Success! 5 passed, 0 failed.
```

## Step 3: Build in four mistakes

Real mistakes, all seen at real companies. Make one, run `./check.sh`, read the message, undo it with `git checkout modules`.

| | File | Change | What could happen? |
|---|---|---|---|
| 1 | `modules/server/main.tf` | `http_put_response_hop_limit = 1` to `2` | |
| 2 | `modules/database/main.tf` | `publicly_accessible = false` to `true` | |
| 3 | `modules/pipeline/main.tf` | in `who`, end the last line with `/*"` instead of the repository and environment | |
| 4 | `modules/network/main.tf` | in `aws_route_table_association.private`: the *public* table | |

```text
The metadata service must ask for a token and must not answer containers.
The database must be private and encrypted.
A star in the trust policy lets strangers in.
The private subnets use a route table that leads to the internet.
```

Fill in the last column in your own words. Number 4 is only one word, and in a pull request with 300 lines nobody would see it.

## Step 4: A fifth one

Find a mistake that the tests do **not** notice. (Idea: the time of the backup. Or the budget.) Then write the test. The files in `modules/*/tests` show how it goes.

## Step 5: Build it

```bash
python rehearse.py
```

It takes about two minutes. 75 things, in a pretend AWS:

```text
Apply complete! Resources: 75 added, 0 changed, 0 destroyed.
(built in 89 s)

Somebody changes the address of the database by hand. What does Terraform say?
      ~ insecure_value  = "somewhere-else.example.com" -> "meridian-live.….rds.amazonaws.com"

Is the password of the database in the state file?  No.
```

Look around in it, with `python rehearse.py --shell`:

```bash
terraform state list | wc -l
terraform state show module.database.aws_db_instance.this
terraform output
```

> [!NOTE]
> A pretend AWS keeps lists. It does not check whether you have the rights, whether a type of server exists on your plan, or whether the parts really talk to each other. When it says yes, that is a good sign, but no proof. So the real test follows in lab 11.4.

## You are finished when

- [ ] Your drawing and ours agree
- [ ] You have seen all four messages, and can say what would have happened
- [ ] You have written a fifth test, and it fails when it should
- [ ] `git status` shows only your new test

## If something does not work

| What you see | What to do |
|---|---|
| `BAD … neatly formatted` | `terraform fmt -recursive .` |
| `rehearse.py` stops with "could not answer" | Another version of the pretend AWS. `pip install -U "moto[server,proxy]"` |
| The disk is full | The AWS plugin is there only once, in `~/.terraform.d/plugin-cache`. Do not delete the line with this folder in `check.sh`: without it, each folder fetches its own copy, and we ended at 6 GB |

## Clean up

`exit` in the shell, `git checkout modules` if a mistake is still in.

Next: [Lab 11.3, A safe place for the notebook](lab-11-3-a-safe-place.md)
