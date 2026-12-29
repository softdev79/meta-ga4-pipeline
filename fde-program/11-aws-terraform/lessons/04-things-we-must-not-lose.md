# Lesson 11.4: Things we must not lose

*Reading: 10 minutes. You need: lesson 11.3, lesson 10.7.*

At the end of Module 10 the database stood in the cluster, on one disk, on one server. "And who makes the backups?" asked Harish. You looked at the floor.

Today we move the most valuable thing of Meridian into a house with a caretaker.

## RDS: PostgreSQL with a caretaker

**Amazon RDS** runs an ordinary PostgreSQL. Your program notices no difference. But AWS does the work that nobody wants at night:

- a backup each night, and in between each change, so you can go back to any minute
- updates, in a time window that you choose
- a new disk when the old one dies
- if you pay for it: a second copy in another zone that takes over by itself

What it does **not** do: slow questions, missing indexes, and wrong data. These stay yours.

```hcl
resource "aws_db_instance" "this" {
  engine                  = "postgres"
  instance_class          = var.size            # db.t4g.micro on the Free plan
  storage_encrypted       = true
  publicly_accessible     = false
  multi_az                = var.second_copy     # twice the price
  backup_retention_period = var.backup_days
  backup_window           = "19:30-20:00"       # UTC. In India that is 01:00 to 01:30 at night
  deletion_protection     = var.protect
}
```

Look at the comment about the time. AWS thinks in UTC. More than one Indian shop has its backup window in the middle of the evening business, because somebody forgot 5 hours and 30 minutes.

## The switch that protects

`protect = true` does two things: nobody can delete the database by accident, and at the end a last snapshot is taken. In the lab it is `false`, because you want to clean up in the evening. For real data it must be `true`.

A lab setting in the live system is one of the most common accidents of all. So the variable has a sentence that says it, and a test that checks it.

## Between server and database

The connection goes through our private streets. Nevertheless we encrypt it, with one word at the end of the address:

```text
postgresql+psycopg://meridian:…@DATABASE/meridian?sslmode=require
```

Be exact, because Meera will be. `require` means: encrypted. It does **not** mean that we checked who is at the other end. For that you need `verify-full` and the certificate of AWS. It is on the list for Module 13.

## A shared notepad

In Module 7 you calculated that a cache answers 95 of 100 questions. **Amazon ElastiCache** with Valkey (the free version of Redis) is such a notepad for all copies of the backend.

We measured it with the real code: 20 questions for the products gave **1 look into the database and 19 answers from the notepad**. Then we switched the cache off in the middle: **0 errors**. The shop became a little slower. That was all.

This is no luck. It is one rule in `cache.py`: every trouble with the cache means "calculate it yourself". You remember the failed cache of 2019: the shop stood still because the notepad was gone.

**A cache may make the shop faster. It must never be able to stop it.**

A true story from building this: an answer from the cache looked different from a fresh one. The time ended with `Z` in one and with `+00:00` in the other. Both are correct, and one program stumbled over it. So we now have a test: *both answers must be the same, letter by letter.*

## Passwords

They lie in **Parameter Store**, encrypted. The server may read exactly the ones under `/meridian/live/`, and nothing else. Nobody types them, nobody knows them.

There is also **Secrets Manager**. It can change passwords by itself every month, and it costs around 0.40 USD per secret and month (look up the price). For six passwords in a lab, Parameter Store is enough. For a bank, take Secrets Manager.

New passwords for everything took us **23 seconds**, with 2,409 visits during that time and no error. If this is a one-line change, people really do it.

## Try it

Which data of Meridian is in the database, and which is still on the disk of the server? (The notes of the agent, the documents of the copilot, the ledger of the gateway. If the server burns, they are gone. This is a good first question for Module 12.)

## What goes wrong

- **Backups that nobody has ever tried.** A backup is a hope. A restore is a proof. Module 12.
- **The Free plan has limits.** It may refuse more than one day of backups. So our default is 1.
- **"The database is slow, take a bigger one."** First look at the slow questions. We write down each one that takes longer than half a second.

## Remember

- RDS takes the night work. Your questions and your data stay your job.
- Lab settings and live settings are different. Name them and test them.
- The cache must never be able to stop the shop.

## Check yourself

**1. What does a second copy in another zone protect you from, and what not?**

<details>
<summary>Answer</summary>

From the failure of a server or a zone. Not from a wrong `DELETE`: the copy deletes it as well, in the same moment. For that you need backups.

</details>

**2. What does `sslmode=require` leave open?**

<details>
<summary>Answer</summary>

It encrypts, but does not check the identity of the other side. Somebody between the two could pretend to be the database. `verify-full` checks it.

</details>

**3. The cache dies during the sale. What do customers notice?**

<details>
<summary>Answer</summary>

With our rule: slower pages, no errors. But the database suddenly gets twenty times as many questions. So you must have tested whether it can bear them.

</details>

Next: [Lesson 11.5, A server you may throw away](05-a-server-you-may-throw-away.md)
