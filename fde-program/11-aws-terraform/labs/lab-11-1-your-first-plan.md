# Lab 11.1: Your first plan

| | |
|---|---|
| **Time** | 90 minutes |
| **Cost** | 0. You build in a pretend AWS on your own computer |
| **AWS services** | none (pretended: S3, Parameter Store) |
| **You need** | [Terraform](https://developer.hashicorp.com/terraform/install) 1.15 or newer, Python, lessons 11.1 and 11.2 |
| **You learn** | plan, apply, drift, and the sign that you must never overlook |

## Step 1: A pretend AWS

```bash
cd fde-program/11-aws-terraform/project
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python rehearse.py --first
```

The first time, the AWS plugin is downloaded (several hundred megabytes). Then:

```text
Terraform is ready ("terraform init" is done), and the pretend AWS is empty. Try:
  terraform plan
  terraform apply
You are in a copy (/tmp/meridian-rehearsal-…/project/first-steps). "exit" throws everything away.
```

You are now in a new shell. In here, Terraform talks to a program that pretends to be AWS. Your real account is not touched.

## Step 2: Read a plan

```bash
terraform plan
```

It is long. Read only three things: the lines with `#`, everything that is *not* `(known after apply)`, and the last line:

```text
Plan: 6 to add, 0 to change, 0 to destroy.
```

Count the six in `main.tf`. Where do three of them come from, although there is only one block?

```bash
terraform apply
terraform state list
```

```text
Apply complete! Resources: 6 added, 0 changed, 0 destroyed.
```

> [!NOTE]
> A second `terraform plan` should say "No changes". The pretend AWS forgets some labels, so here it says `1 to change` (only `tags_all` of the bucket). The real one does not do this. You will see it in lab 11.3.

## Step 3: Somebody clicks

Terminal games: somebody changes a value by hand, without Terraform.

```bash
python -c "import boto3; boto3.client('ssm').put_parameter(Name='/meridian/first-steps/warehouse/BHI', Value='Navi Mumbai', Type='String', Overwrite=True)"
terraform plan
```

```text
      ~ insecure_value  = "Navi Mumbai" -> "Bhiwandi"
```

Say aloud what this line means. Then `terraform apply`, and it is repaired.

## Step 4: A new warehouse

Open `main.tf` (you are in the copy) and add `, MAA = "Chennai"` to the list. Before you type `plan`: how many to add, how many to change? Write it down.

<details>
<summary>Answer</summary>

`1 to add, 1 to change`. The new note, and the welcome text, which counts the warehouses. (Here in the pretend AWS perhaps one more change, the labels of the bucket.)

</details>

Now write `Maa` instead of `MAA`:

```text
Error: Invalid value for variable
A warehouse code has exactly three capital letters, for example BLR.
```

The mistake is found before anything is built. Write such a rule for everything that people type.

## Step 5: The dangerous sign

Correct the code. Then change the name of the bucket: `meridian-first-steps-` becomes `meridian-notes-`. Only `plan`, no `apply`!

```text
  # aws_s3_bucket.notes must be replaced
...
Plan: 3 to add, 0 to change, 3 to destroy.
```

One changed word, three things deleted. Find the line with `forces replacement`. What would have happened to the files in the bucket?

Now write this into the bucket, and plan again:

```hcl
  lifecycle { prevent_destroy = true }
```

What does Terraform say now? This is how you protect things that must never be deleted.

## Step 6: Look into the notebook

```bash
python -m json.tool terraform.tfstate | less
```

Search for `Bhiwandi`. You can read it. Now imagine that it were a password.

## You are finished when

- [ ] You can explain `+`, `~` and `-/+`
- [ ] You guessed the numbers of a plan before you saw it
- [ ] You have seen drift, and removed it
- [ ] You know what `forces replacement` means

## If something does not work

| What you see | What to do |
|---|---|
| `Please install Terraform first` | Install it, open a new terminal, `terraform version` |
| `init` waits for a long time | The AWS plugin is large. It is loaded only once |
| `No module named moto` | The virtual environment is not active: `source .venv/bin/activate` |
| `Instance cannot be destroyed` | That is `prevent_destroy`. Remove the line again |

## Clean up

`exit`. The copy and the pretend AWS are gone.

Next: [Lab 11.2, The whole house, only pretended](lab-11-2-only-pretended.md)
