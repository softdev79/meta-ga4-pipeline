# Lab 11.3: A safe place for the notebook

| | |
|---|---|
| **Time** | 75 minutes |
| **Cost** | 0 (a few kilobytes in S3) |
| **AWS services** | S3, Systems Manager Parameter Store |
| **You need** | An [AWS account](../../00-start-here/03-aws-account.md), Terraform, the [AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html) 2.32 or newer |
| **You learn** | Terraform with the real AWS, a shared state, a lock |

> [!NOTE]
> These files were built and tested with a pretend AWS, not with a real account. Texts of the console may look a little different.

## Step 1: Log in without a key

On your own computer:

```bash
aws login --region us-east-1
aws sts get-caller-identity
```

A browser window opens, you sign in with your own user (not the root user), and that is all. The rights are lent and end by themselves. **You need no access key for this program.** If an old guide tells you to put one into a file: do not.

`get-caller-identity` must show *your* account. Get used to this question before every `apply`. Building in the wrong account is a classic.

## Step 2: First steps, for real

```bash
cd first-steps
terraform init
terraform plan
terraform apply
$(terraform output -raw read_the_note)
```

```text
Meridian has 3 warehouses: Bhiwandi, Bengaluru, Gurugram.
```

And a second `terraform plan`:

```text
No changes. Your infrastructure matches the configuration.
```

This is the most beautiful sentence of the module.

## Step 3: Click, and be caught

Open the console: **Systems Manager → Parameter Store**. Change `/meridian/first-steps/warehouse/BHI` by hand. Then `terraform plan`. Decide: who was right?

## Step 4: The bucket for the notebook

```bash
cd ../bootstrap
terraform init && terraform apply
terraform output -raw backend | tee ../live/backend.hcl
```

```text
bucket       = "meridian-terraform-state-123456789012-us-east-1"
region       = "us-east-1"
use_lockfile = true
```

## Step 5: Move the notebook

The state of `first-steps` still lies on your laptop. Move it. In `first-steps/main.tf`, write into the `terraform` block:

```hcl
  backend "s3" { key = "first-steps.tfstate" }
```

```bash
cd ../first-steps
terraform init -migrate-state -backend-config=../live/backend.hcl
terraform plan
```

Again `No changes`. Now a second person could work with it. Try it: clone the repository into another folder, write the same line, `terraform init -backend-config=…`, `terraform plan`. No second bucket, unlike Rahul in lesson 11.2.

## Step 6: Two at the same time

Terminal 1: `terraform apply`, and do **not** answer the question. (If there is nothing to do, change something small first.) Terminal 2, in the other folder:

```bash
terraform plan
```

```text
Error: Error acquiring the state lock
  Who:       arjun@laptop
```

Answer in terminal 1, and it works in terminal 2.

## You are finished when

- [ ] You have used AWS from your computer without an access key
- [ ] You have seen "No changes"
- [ ] The state lies in the bucket, and two folders use it
- [ ] You know who holds the lock

## If something does not work

| What you see | What to do |
|---|---|
| `aws: … invalid choice: 'login'` | Your AWS CLI is too old. `aws --version` must say 2.32 or higher |
| No browser on this computer | `aws login --remote` gives you an address for another one |
| `No valid credential sources found` | The rights have ended: `aws login` again |
| `BucketAlreadyExists` | Somebody in the world has this name. Change it a little |
| The lock stays, although nobody works | A crash. Ask first, then `terraform force-unlock ID` |

## Clean up

```bash
terraform destroy        # in first-steps
git checkout main.tf
```

**Keep the bucket with the state.** You need it for lab 11.4. It costs practically nothing.

Next: [Lab 11.4, Meridian goes live](lab-11-4-meridian-goes-live.md)
