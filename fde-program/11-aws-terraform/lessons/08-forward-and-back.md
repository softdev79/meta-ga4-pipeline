# Lesson 11.8: Forward and back

*Reading: 10 minutes. You need: lessons 11.7 and 10.5.*

Friday, 16:40. "It is only a small change," says somebody. You know how this story ends.

But why does it end like that? Not because of Friday. Because nobody knows how to get back.

## The way back is the way forward

```bash
./release.sh             # build this commit and bring it out
./release.sh --list      # which releases are there?
./release.sh 3fd25fb2c1  # bring out an old one: this is how you go back
```

There is no special "undo" command, and that is the point. The way back is the same script with another number. So it is used every day, and it works on the bad day.

For this, a release must never change. Our registry is set to `IMMUTABLE`: what lies under number 4711 stays there for ever. In many companies there is only `latest`, and the answer to "what ran yesterday?" is a shrug.

## The server checks itself

![A release that goes back by itself](../images/release.png)

`release.py` on the server does the following:

1. Fetch the file of this release. Give Kubernetes the addresses and passwords of this place.
2. Apply it, and wait until all copies are ready.
3. **Visit the pages like a customer.** `/` must answer 200, `/api/auth/me` must answer 401, and so on.
4. Not healthy after four minutes? Then **start the last good release again**, and report the failure.

A good release takes 15 seconds from the word "start". Then we tried the bad cases, while visitors were clicking all the time:

| | Time | Visits | Errors |
|---|---|---|---|
| A broken release, and back by itself (patience shortened for the test) | 39 s | 4,777 | **0** |
| All passwords new | 23 s | 2,409 | **0** |

The broken one never got a visitor, because it never became ready (lesson 10.5).

Step 3 is there because of a true story. Our first version reported "running" as soon as Kubernetes was content. But the front door was not open yet, and for some seconds the customers saw nothing. **Kubernetes says that the programs are well. Only a visit says that the shop is well.**

## What cannot be undone

Code goes back in seconds. **Data does not.**

Suppose the new version renames the column `phone` to `mobile`. You go back, and the old version asks for `phone`. Now nothing works, neither forward nor back.

So changes to the database are done in steps, each of which fits both versions:

1. **Add** the new column. The old version does not see it.
2. New code writes both, and reads the new one if it is there.
3. Copy the old values, in small portions.
4. Some weeks later, when nobody wants to go back any more: **remove** the old column.

It is slower. It lets you sleep. People call it *expand and contract*.

## Who tells you?

If nobody looks, a broken shop stays broken. Terraform has built four alarms that send you an e-mail:

- **Visitors see errors.** More than 5 percent. This is the most important one, because it is what customers feel.
- **The server does not answer.**
- **The disk of the database is nearly full**, less than 2 GB.
- **The database is very busy**, for 15 minutes.

And a budget: half of the money is gone, or it will not be enough for the month.

One detail makes all of it useless: after the first `apply` you get a mail from AWS, "Confirm subscription". **Without this click no alarm ever arrives.** And nobody tells you that, except this lesson.

More alarms are not better. Module 12 shows how a team stops reading them.

## Try it

You want to split the column `name` into `first_name` and `last_name`, without a second of standstill. Write down the steps. After each one: does the version before still work?

## What goes wrong

- **Undo that was never tried.** Go back once in a quiet week. You will find something.
- **The login of the registry.** It is valid for 12 hours. A server that starts a copy after this time could not fetch the image. We renew it with each release, and so a very old server needs a release from time to time.
- **Two releases at once.** The second one overtakes the first. A lock on the server makes them queue up.

## Remember

- Going back is a normal release with an older number.
- Visit the shop like a customer before you say "done".
- Code goes back in seconds, data only if you planned it.

## Check yourself

**1. Why is `latest` a bad name for a release?**

<details>
<summary>Answer</summary>

It means something else each day. You cannot say what is running, and you cannot go back to it.

</details>

**2. The new release has removed a column, and it has a bug. Can you go back?**

<details>
<summary>Answer</summary>

No, the old code needs the column. Repair forwards, or restore from the backup and lose the newest orders. That is why you remove columns only weeks later.

</details>

**3. The release script checks that `/api/auth/me` answers 401. Why is an error a good sign here?**

<details>
<summary>Answer</summary>

401 means "please log in". It proves that the backend is alive and that the door is locked. A 200 without login would be a catastrophe.

</details>

Next: [Lesson 11.9, What does it cost?](09-what-does-it-cost.md)
