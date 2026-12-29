# Lesson 11.2: The notebook

*Reading: 10 minutes. You need: lesson 11.1.*

Arjun's nephew Rahul helps you this week. On Monday you build the network, on your laptop. On Tuesday he downloads the files from Git, types `terraform apply`, and gets a second network. Then a second everything. On Wednesday there is a bill, and a conversation.

The files were the same. What was missing?

## Terraform keeps a notebook

After each `apply`, Terraform writes down what it built: "`aws_s3_bucket.notes` in the files is the bucket `meridian-first-steps-1234…` in reality." This notebook is the **state**, a file called `terraform.tfstate`.

![Three things that are compared](../images/state.png)

So there are always three things: your files (the wish), the state (what I remember), and AWS (what is there). Without the state, Terraform sees your wish and remembers nothing. So it builds everything again.

Rahul had your files, but not your notebook.

## A safe place for it

The notebook does not belong into Git: two people cannot write into it at the same time, and there can be secrets in it. It belongs into a bucket that all can reach:

```hcl
backend "s3" {
  bucket       = "meridian-terraform-state-…"
  key          = "live.tfstate"
  region       = "us-east-1"
  use_lockfile = true
}
```

Four rules for this bucket, all in `project/bootstrap/main.tf`:

1. **Old versions stay.** A damaged state can be taken back.
2. **Encrypted, and never public.** Who has the state knows your house.
3. **A lock.** The last line. While one person works, all others wait:

```text
Error: Error acquiring the state lock
  Who:       arjun@laptop
```

4. **It lives apart.** The bucket has a small project of its own. Otherwise you would delete the notebook together with the house.

That little project keeps its own notebook on your laptop. Somebody has to be first.

## Secrets in the notebook

Now the uncomfortable part. Write a password into a resource, and Terraform writes it into the state, readable. Whoever can read the bucket can read the database. Many companies have found this out from an auditor.

Since 2025 there is a better way, with two new words. We use both for all passwords:

```hcl
ephemeral "random_password" "new" {        # exists only while Terraform runs
  length  = 40
  special = false
}

resource "aws_ssm_parameter" "this" {
  type             = "SecureString"
  value_wo         = ephemeral.random_password.new.result   # _wo: write only
  value_wo_version = var.generation
}
```

- **ephemeral**: this value is never written down, not in the state and not in a plan.
- **`_wo`, write only**: Terraform hands the value to AWS and forgets it.

But if it has forgotten the value, how does it know when to change it? Only when *you* add one to the version. So "all passwords new" is a one-line change.

We did not believe it, so our rehearsal looks into the state after building 75 things:

```text
Is the password of the database in the state file?  No.
```

## When the world is different

Somebody changes something by hand. The plan notices it, because it compares all three:

```text
  ~ resource "aws_ssm_parameter" "warehouse" {
      ~ insecure_value  = "Navi Mumbai" -> "Bhiwandi"
```

Read the arrow correctly: from what is there (`Navi Mumbai`) to what your file says. This is **drift**. There are two honest answers. The person was wrong: `apply`, and it is changed back. The person was right: change the file, then the plan is empty again. What you must not do is to look away.

## What was there before you

Harish's eleven servers are in no notebook. You can take them in without building them new:

```hcl
import {
  to = aws_s3_bucket.old_photos
  id = "meridian-photos-2019"
}
```

`terraform plan -generate-config-out=found.tf` even writes a first version of the file. Then you clean up until the plan says `No changes`. Take one thing after the other, beginning with something harmless.

## Try it

Which three things in *your* AWS account were built by hand in Modules 1 to 3? Would you still know how?

## What goes wrong

- **The state in Git.** Then the secrets are in Git, too. Our `.gitignore` forbids it.
- **`force-unlock` as a habit.** The lock is there for a reason. First ask the person whose name is in the message.
- **Deleting the state "to start fresh".** Then everything still exists and still costs money, but nobody knows it any more.

## Remember

- Files, state, reality: a plan compares all three.
- The state lies in a private bucket with versions and a lock, never in Git.
- Secrets: `ephemeral` and `_wo`, so they never land in the notebook.

## Check yourself

**1. You lose the state file. Are your servers gone?**

<details>
<summary>Answer</summary>

No, everything runs on. But Terraform does not know it any more and would build it a second time. Take an old version from the bucket, or bring the things back in with `import`.

</details>

**2. How do you give the database a new password when Terraform does not know the old one?**

<details>
<summary>Answer</summary>

Add one to the version (`secret_generation` in our project). Terraform makes a new password, writes it to AWS, and forgets it. Then bring out the release again, so that the programs read it.

</details>

**3. The plan wants to change something that you never touched. What does it mean?**

<details>
<summary>Answer</summary>

Drift: somebody or something changed it outside of Terraform. Find out who and why, before you type `yes`. Perhaps it was a repair at night.

</details>

Next: [Lesson 11.3, A piece of land](03-a-piece-of-land.md)
