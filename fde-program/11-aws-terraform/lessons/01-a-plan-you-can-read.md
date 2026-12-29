# Lesson 11.1: A plan you can read

*Reading: 10 minutes. You need: Module 10, and an AWS account for the later labs.*

"The website of the stores runs on AWS already," says Harish. He opens the console. Eleven servers. Three are called `test`, one is called `test-new-FINAL`. "The man who clicked this together left in March. I do not switch anything off, because I do not know what is connected to what."

Nobody can build this again. Nobody can check it. Nobody can say what changed last Tuesday.

You have clicked in the console yourself, in the first modules. For learning, that is right. For a client, it is a debt.

## Write it down instead

**Infrastructure as code**: a text file says what should exist, and a program makes it so. You know this idea already. In Module 10 you wrote wishes for Kubernetes. In the labs before, CloudFormation built your stacks. Now you learn **Terraform**, because you will meet it at most clients: it can build on AWS, on other clouds, on GitHub, and at your monitoring company, all with the same language.

The smallest useful piece looks like this:

```hcl
resource "aws_s3_bucket" "notes" {
  bucket = "meridian-first-steps-${data.aws_caller_identity.me.account_id}"
}
```

Read it from left to right: a *resource* (something to build), of the type `aws_s3_bucket`, which we call `notes` in our files. In the brackets are its properties. `data` is the opposite of `resource`: it builds nothing, it only asks AWS something.

## Four commands

![The four commands](../images/loop.png)

- `terraform init` fetches the plugin that knows AWS.
- `terraform plan` compares your files with reality and tells you what it *would* do.
- `terraform apply` does it, after you have typed `yes`.
- `terraform destroy` takes everything away again.

The second one is the reason why people love Terraform. A plan is a promise that you can read before anything happens:

```text
Plan: 6 to add, 0 to change, 0 to destroy.
```

## Three signs

| Sign | Meaning | What you do |
|---|---|---|
| `+` | will be created | Read it |
| `~` | will be changed, and stays the same thing | Read what changes |
| `-/+` | **will be deleted and made new** | Stop. Think. |

The third one is the dangerous one. We changed one word in the name of the bucket, and this is the plan:

```text
  # aws_s3_bucket.notes must be replaced
      ~ bucket  = "meridian-first-steps-123456789012" -> "meridian-notes-123456789012" # forces replacement
Plan: 3 to add, 0 to change, 3 to destroy.
```

A bucket cannot be renamed. So Terraform throws the old one away, with everything in it, and makes a new one. For a bucket of notes, all right. For the database of a client, it is the end of your career there. **Always read the last line first.** If "to destroy" is not zero, you must know why.

## One line for many things

Meridian has three warehouses. You do not write three blocks. You write one, and a list:

```hcl
resource "aws_ssm_parameter" "warehouse" {
  for_each       = var.warehouses   # { BLR = "Bengaluru", BHI = "Bhiwandi", GGN = "Gurugram" }
  name           = "/meridian/first-steps/warehouse/${each.key}"
  type           = "String"
  insecure_value = each.value
}
```

A new warehouse in Chennai is one more word in the list. The plan says `1 to add, 1 to change`: the new note, and the welcome text, which names all warehouses. Nothing else is touched.

There is an older way with `count = 3`, which numbers the things: 0, 1, 2. Take the first out of the list, and all others move up by one. Terraform then wants to change or delete them all. Take `for_each`.

## Try it

Open `project/first-steps/main.tf`. It has 65 lines. Which resource must be built before which one? You find no "first do this, then that" anywhere. Look for the places where one block mentions another.

## What goes wrong

- **"I only quickly changed it in the console."** The next `apply` changes it back. That is called *drift*, and you will see it in lab 11.1.
- **`apply` without reading.** Two hundred lines of plan, "it will be fine". Make small changes, then the plans are short.
- **A plan is not harmless.** It reads everything, also secrets, with the rights of the person who starts it. This is important when a robot makes plans for the pull requests of strangers (lesson 11.7).

## Remember

- The file says what should exist. The plan says what would happen. Then you decide.
- `must be replaced` means: delete first, then build new.
- Use `for_each`, not `count`, for lists of things.

## Check yourself

**1. What is the difference between `resource` and `data`?**

<details>
<summary>Answer</summary>

`resource` builds something and looks after it. `data` only asks for something that already exists.

</details>

**2. The plan says "2 to add, 0 to change, 1 to destroy". You only wanted to add something. What do you do?**

<details>
<summary>Answer</summary>

Do not type `yes`. Look for `must be replaced` and for `forces replacement`: that line shows which property is the reason. Perhaps somebody else changed something too.

</details>

**3. Why does nobody write down in which order the things are built?**

<details>
<summary>Answer</summary>

Terraform sees it itself. When one block mentions another (`aws_s3_bucket.notes.id`), the other one must be there first. Everything else is built at the same time.

</details>

Next: [Lesson 11.2, The notebook](02-the-notebook.md)
