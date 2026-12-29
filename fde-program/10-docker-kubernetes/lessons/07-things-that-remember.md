# Lesson 10.7: Things that remember

*Reading: 9 minutes. You need: lessons 10.4 and 10.5.*

There is an old saying among Kubernetes people: you can treat programs like **cattle or like pets**. Cattle has numbers. If one is missing, you get another one. A pet has a name, and if it is ill, you sit beside it at night.

The backend is a number. The database is Bello.

## Where does it remember?

Ask this about each service: **if I kill it now and start a new one, what is lost?**

| Service | Remembers | So |
|---|---|---|
| dashboard | nothing | as many as you like |
| backend | nothing, all is in the database | as many as you like |
| copilot | questions, in a small file | **one** |
| agent | conversations and open refunds, in a file | **one** |
| gateway | budgets and settings, in a file | **one** |
| database | everything | one, with a name and a disk |

Why only one, if there is a file? Because two programs that write into the same small file disturb each other. And two copies with two files know different things: Sofia releases a refund at copy A, and copy B has never heard of it.

It is not laziness. It is a decision with a price: at each release, the copilot is away for some seconds.

```yaml
replicas: 1
strategy: {type: Recreate}      # first stop the old one, then start the new one
```

On AWS we took the same service and stored its memory in DynamoDB (lab 5.5). Then the program remembers nothing, and there can be as many as you like. **Take the memory out of the program**, that is the whole trick of scaling. In Module 11 we do the same with the database.

## A disk that stays

A pod dies, and its files die with it. If they should stay, it says so:

```yaml
kind: PersistentVolumeClaim
metadata: {name: copilot}
spec: {accessModes: [ReadWriteOnce], resources: {requests: {storage: 1Gi}}}
```

"I need 1 GB which survives me." The cluster looks for a place: on your laptop a folder, on AWS an EBS disk. You do not have to know which one. `ReadWriteOnce` means: only one server at a time.

## The database has a name

For it there is an own kind, the **StatefulSet**. The difference to a Deployment is in the names:

```text
api-7fc74cd644-9bwp8      somebody
db-0                      always the same, always with the same disk
```

If `db-0` dies, `db-0` comes back and finds its old data. Let us check it, because believing is not enough:

```bash
kubectl -n meridian exec db-0 -- psql -U meridian -Atc "select count(*) from orders"
kubectl -n meridian delete pod db-0
# wait until it is there again, and ask once more
```

And should you run your database in Kubernetes? You *can*. Backups, updates, a second copy, moving at three o'clock at night: all of it is then your job. For most companies the honest answer is **no**, take RDS. We do it here so that you understand it, and move out in Module 11.

## Things that happen once

Before the backend starts, somebody must create the tables. That is no service that runs all the time. It is a task with an end:

```yaml
kind: Job
spec:
  backoffLimit: 10          # the database may need a moment, try again
```

Two things about it. A Job **cannot be changed** when it has run. Only deleted and made again. The first `apply` with a new version will tell you so, with a long red text. And: write it so that twice does not hurt (`--if-empty`). You know why.

If it should happen each night, there is `CronJob`. That is the timer from Module 9 in the clothes of Kubernetes.

## And the backups?

A PersistentVolume is **no backup**. It survives the death of a pod. It does not survive `kubectl delete namespace meridian`, and also not a wrong `DELETE FROM orders`. What you have learned in lesson 9.9 counts here, too: a copy somewhere else, and a restore that you have tried.

## Try it

Go through the table at the top for a system that you know: the website of your college, WhatsApp, an ATM. Which part remembers something, and where?

## What goes wrong

- **Two copies of a program that writes a file.** It works in the test with one visitor.
- **`kubectl delete` with a claim in it.** The disk goes, too. Look into the file before you delete it.
- **Sessions in the memory.** "Sometimes I am logged out." The login lives in copy 1, and the click went to copy 2. Our tokens (Module 3) do not have this problem.

## Remember

- Ask: what is lost if I kill it now?
- What remembers something in a file has one copy. Take the memory out, and it can grow.
- A disk that survives a pod is no backup.

## Check yourself

**1. Why does the copilot have only one copy, but the backend up to six?**

<details>
<summary>Answer</summary>

The copilot writes into a file, two copies would disturb each other or know different things. The backend keeps everything in the database.

</details>

**2. What is different about a StatefulSet?**

<details>
<summary>Answer</summary>

Its pods have fixed names and always get their own disk back.

</details>

**3. "We have PersistentVolumes, so we do not need backups." What do you answer?**

<details>
<summary>Answer</summary>

The volume only survives the pod. A wrong command, a deleted namespace or a broken disk still destroys the data. A copy elsewhere and a tested restore are needed.

</details>

Next: [Lesson 10.8, Who may talk to whom?](08-who-may-talk-to-whom.md)
