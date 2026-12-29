# Lesson 12.4: A copy is not a backup

*Reading: 10 minutes. You need: lesson 12.3.*

A new colleague wants to delete one test order. He types:

```sql
DELETE FROM orders
```

and presses Enter, before he has written the `WHERE`. 6,496 orders are gone.

"No problem," says somebody. "We have a copy!" You look at the copy. It has 0 orders. It took half a second.

**A copy repeats everything, very fast. Also the mistakes.** It protects you from a dead machine. It does not protect you from a person, a bad release, or a thief.

## The backup and the diary

A backup is a picture of one moment, usually at night. For PostgreSQL there is also the *diary* (WAL): each change is written there first. If you keep both, you can go to **any second**: take the picture of last night, and read the diary up to just before the accident.

![The picture of last night, and the diary](../images/diary.png)

This is called *point in time recovery*. RDS does it by itself, as long as backups are switched on. The newest moment is about five minutes ago. This is your RPO against mistakes.

## Beside, never over

The shop is still open. Since the accident, 942 new orders came in. If you now put the old state over the new one, you make the second catastrophe yourself.

So this is how it goes (`replica.py oops`):

```text
--- 1. When exactly was it? The log knows:
  2026-12-29 10:01:30.426 UTC LOG:  statement: DELETE FROM orders
--- 2. A third server starts from last night's backup and reads the diary up to that moment, not further
  it has 6,511 orders, as if nothing had happened
--- 3. Bring the missing orders back into the open shop. Never put the old state over the new one

Now: 7,452 orders = 6,511 from before the accident + 941 from after it.  Time: 2 seconds
```

Restore **next to it**, compare, bring back what is missing. AWS forces you to do this: a restore always makes a new database. People find this annoying until they need it.

(942 or 941? One order was being saved in the same moment as the accident, and is in both piles. If you count, count to the end.)

## Hope and proof

On 31 January 2017 a tired person at GitLab deleted the folder of the wrong database, late in the evening. Then they looked for the backups. They had five different ways of backing up, and none of them worked properly: one had failed for a long time, and the mails about it had not arrived. They were saved by a copy that somebody had made by hand, by chance, six hours before. They wrote [a very honest report](https://about.gitlab.com/blog/2017/02/10/postmortem-of-database-outage-of-january-31/) about it. Read it. It is one of the best texts in our profession.

What we learn from it: **nobody wants a backup. Everybody wants a restore.** So try it, with a clock, every three months. Only then you know your RTO. Before that, it is a hope.

## Which things have no backup?

Now the homework from lesson 11.4. On the disk of our server are:

| What | Is it a loss? | What do we do? |
|---|---|---|
| Documents of the copilot | No. They can be read in again from the sources | Write down how, and measure how long it takes |
| Notes of the agent: which refunds wait for a "yes" | **Yes.** Customers wait for their money | Into the database, or a copy each hour into S3 |
| The ledger of the gateway: who has used how much | A little. The budgets start again at zero | A copy each night is enough |

This list is worth more than each product you can buy. Make it for every client, and ask of each line: "What if this burned now?"

## Where does the backup live?

Not next to the original. A thief who has the keys of the server deletes the backups first. The old rule is **3-2-1**: three copies, on two kinds of storage, one of them somewhere else. In AWS today: one copy in another account, which even the administrators of the first one cannot delete.

## Try it

Look at your own laptop. What would be gone if it fell into the river today? When did you last get a file back from your backup?

## What goes wrong

- **Backups in the same account with the same key.** One stolen key, and both are gone.
- **The restored database is locked.** Wrong network, wrong security group, password unknown. You learn this in the drill, or on the bad day.
- **Keeping only one day.** Many mistakes are noticed after a week. Live needs 7 days or more. (Our lab has 1, to keep the free plan happy.)

## Remember

- A copy protects from dead machines. A backup protects from people.
- Restore next to it, and bring back what is missing.
- A backup is a hope. A restore with a clock is a proof.

## Check yourself

**1. We have a synchronous copy in another building. Do we still need backups?**

<details>
<summary>Answer</summary>

Yes. The copy repeats a wrong `DELETE` at once. Only a backup knows yesterday.

</details>

**2. Why do we not simply go back to the state before the accident?**

<details>
<summary>Answer</summary>

Because all orders since the accident would then be lost. Customers have a confirmation for them.

</details>

**3. "We make backups every night." What are your next two questions?**

<details>
<summary>Answer</summary>

"When did you last restore one, and how long did it take?" And: "Who can delete them?"

</details>

Next: [Lesson 12.5, Less, but not dark](05-less-but-not-dark.md)
