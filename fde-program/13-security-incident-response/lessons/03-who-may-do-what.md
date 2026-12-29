# Lesson 13.3: Who may do what?

*Reading: 11 minutes. You need: roles from Module 9 and 11.*

Meera asks for a list: "Who can delete our database?"

You think: Daniel, Harish and me. Then you look. There is a user `deploy` who is always an administrator. There is a role `old-agency` that may do everything, and *anybody in the world* may become it. There is a key from 2023 that nobody remembers. The true answer is: about eleven people and programs, and you know five.

## Three kinds of "who"

In AWS there are three ways to be somebody:

| | Looks like | Use it for |
|---|---|---|
| **The root user** | the e-mail address of the account | the first hour, then never. Second factor, password into the safe |
| **People** | a login in the browser | with a second factor. On the command line `aws login`, which gives keys for a few hours |
| **Programs** | a role | servers, functions, GitHub. No key at all, AWS changes it by itself |

One thing is missing in the table: the **access key** of a user, `AKIA...`. It is valid until somebody deletes it. It has no second factor. It can be copied into a chat, a script, a photo. The big incidents of the cloud begin with one of these again and again. Our drill in lab 13.6 does too.

So the first rule is simple: **no keys that live for ever.** Not one of the modules of this program has needed one.

## The smallest rights that work

![What a stolen key opens](../images/blast.png)

A key will be stolen one day. Then only one thing counts: what does it open? People call this the **blast radius**.

You get to small rights in three steps:

1. **Begin with nothing.** Start the program. It says `AccessDenied` for `s3:PutObject`. Give it that, on that one bucket.
2. **No stars.** `"Action": "*"` is an administrator. `"s3:*"` contains "delete the bucket". `"Resource": "*"` means also the bucket of the finance team.
3. **Look again after three months.** IAM shows for each role which services it has *really* used. Take away the rest.

Compare our own server in Module 11. It may read *its* parameters, fetch *its* images and be reached by Session Manager. If somebody steals its keys, they cannot read a bucket, start a server or make a user.

And rights are not only about thieves. `DELETE FROM orders` in Module 12 was a tired colleague with too many rights.

## The question on the other side

A role has two papers. One says what it *may do*. The other, the **trust policy**, says who may *become* it. Everybody reads the first. The dangerous one is often the second:

```json
"Condition": {"StringLike": {"token.actions.githubusercontent.com:sub": "repo:*"}}
```

This says: every repository on GitHub, in the whole world, may become our release role. It looks like a small star. Name exactly your repository and your environment, as in lesson 11.8.

## Look, do not believe

You have a small tool which asks the account 9 things. It only reads. With `--practice` it builds a messy pretend account and checks that:

```text
HIGH    The root user has no second factor (MFA)
        -> Sign in as root once, add an authenticator app or a passkey, then put the root password away
HIGH    Every repository on GitHub may become the role github-release
        -> Write your repository and the environment into the condition on token.actions.githubusercontent.com:sub
HIGH    Everybody in the world can read the bucket meridian-exports-2023
        -> Is it a public website? Then put CloudFront in front of it. Otherwise remove the policy now, and look who has been there
...
11 high, 6 medium, 1 low
```

We let it look at our own Module 11, too. It found one HIGH, two MEDIUM and one LOW, all about settings of the whole account that Terraform did not touch: no second factor for root, no general lock for buckets, no trail, disks not encrypted by default. We had been quite proud of our code. The account around it was the open window.

## Walls for the whole house

Rights say what somebody may do. A client with several accounts can also draw a line that *nobody* may cross, not even an administrator. It is called a **service control policy** (SCP), and it belongs to AWS Organizations:

```json
{"Effect": "Deny", "NotAction": ["iam:*", "sts:*", "organizations:*", "support:*", "cloudfront:*", "route53:*", "budgets:*"],
 "Resource": "*", "Condition": {"StringNotEquals": {"aws:RequestedRegion": ["us-east-1", "ap-south-1"]}}}
```

"Nobody works outside of these two regions." The thieves in our drill start their servers in Tokyo and São Paulo, because nobody looks there. With this rule, they would have got an error. (Services like IAM and CloudFront have no region of their own, so they are excepted. Try such a rule on a test account first.)

And separate accounts are the strongest wall of all: one for live, one for testing, one for backups. Whoever breaks into testing cannot touch live. This is the answer to the board's question from Module 12: "What if somebody does it on purpose?" The backups lie in an account to which nobody from the daily work has a key.

## Try it

Open the IAM console of your account. How many users do you have, how many access keys, and when was each used last? Delete one that you do not need.

## What goes wrong

- **"Administrator, only until Friday."** Which Friday? Put an end date into the calendar, or into the policy.
- **One user for five people.** Then the log says "deploy did it". Who is deploy?
- **The person who left.** Accounts die on the last working day, not at the next audit. `shop-1` in Module 9 still knew an admin who had left in 2024.

## Remember

- People get a second factor, programs get roles, nobody gets a key for ever.
- Small rights turn a disaster into an incident.
- Read both papers of a role: what may it do, and who may become it?

## Check yourself

**1. A program on your server needs to write into S3. A colleague makes a user with an access key and puts it into `.env`. What do you say?**

<details>
<summary>Answer</summary>

Give the right to the role of the server. The program finds the keys by itself, and AWS changes them every few hours. Nothing to copy, nothing to lose.

</details>

**2. Which role is more dangerous: one that may do everything, but only our server may become it, or one that may read a single bucket, and anybody may become it?**

<details>
<summary>Answer</summary>

It depends on the bucket. If the customer list is in it, the second one is a data breach *today*. The first is dangerous *when* the server is broken into. Both have to go.

</details>

**3. Why does the drill's thief go to Tokyo?**

<details>
<summary>Answer</summary>

The console shows one region at a time. Whoever works in us-east-1 never sees the servers in Tokyo. Only the bill does.

</details>

Next: [Lesson 13.4, Secrets and envelopes](04-secrets-and-envelopes.md)
