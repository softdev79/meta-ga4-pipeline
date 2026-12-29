# Lesson 10.5: Two different questions

*Reading: 10 minutes. You need: lesson 10.4.*

Friday, 16:00. You release a small correction. All lights are green, you go home. On Monday Sofia says: "On Friday at four, some customers got an error. About seventy. What was that?"

It was you. Each release has cost seventy customers something, and nobody noticed.

## Are you alive? Can you work?

Think of a new colleague in the shop. You can ask two questions:

- **"Are you all right?"** If no answer comes, you call an ambulance.
- **"Can you take the next customer?"** "Just a moment, I am still looking for my key." Then you send the customer to somebody else. You do **not** call an ambulance.

Kubernetes asks both, and they lead to very different things:

![Three questions, three consequences](../images/probes.png)

| Probe | Question | If the answer is no |
|---|---|---|
| **startup** | Have you finished starting? | wait, the other two are not asked yet |
| **readiness** | Can you serve customers now? | send no visitors, leave it alone |
| **liveness** | Are you still alive? | **restart it** |

```yaml
readinessProbe: {httpGet: {path: /readyz,  port: 8000}, periodSeconds: 3}
livenessProbe:  {httpGet: {path: /healthz, port: 8000}, periodSeconds: 10}
```

Our backend has two addresses for it. `/readyz` asks the database, too. `/healthz` only says: "I am here."

## The mistake that takes down everything

Why must liveness not ask the database? Imagine you use `/readyz` for both. The database is slow for 30 seconds. Now all copies of the backend answer "no". Kubernetes thinks: all dead, and **restarts all of them**. They come back, all at once, and all of them open new connections to a database that is already out of breath.

A small hiccup has become an outage. And you have built it yourself, with good intentions.

**Liveness only asks about the program itself.** Something that a restart can heal.

## Releasing without anybody noticing

We measured it. Eight customers click without a break, and in the middle of it we release a new version:

![Errors during a release](../images/release.png)

| | Requests | Errors |
|---|---|---|
| 1. Without any probe | 2,084 | **72** |
| 2. With readiness | 2,083 | **67** |
| 3. Also waiting 5 seconds before the stop | 2,872 | **0** |

Surprising, isn't it? Everybody talks about readiness, and it brought almost nothing. Why?

New copies are only used when they are ready. Good. But the problem is on the other side, with the **old** ones. Kubernetes says to the old copy "please stop", and at the same moment to all doors "send nobody there any more". The second message takes a second or two until it has arrived everywhere. During this time customers come to a door behind which nobody stands.

The remedy is almost too simple:

```yaml
lifecycle: {preStop: {sleep: {seconds: 5}}}
```

"When you are told to go, stay five more seconds and serve everybody who still comes. Then close." Zero errors.

And a second line belongs to it: `maxUnavailable: 0`. First a new one starts, then an old one goes. Never fewer than before.

## A bad version

What if the new version does not start at all? Then it never becomes ready. So the old ones are never stopped, and the customer notices nothing. The release hangs, and that is good:

```text
NAME                         READY   STATUS
dashboard-5c959c84d8-4jktf   0/1     ErrImagePull      ← the new one
dashboard-6fc86b4b78-8bvbd   1/1     Running           ← they go on working
dashboard-6fc86b4b78-dx5hw   1/1     Running
```

```bash
kubectl rollout undo deployment/dashboard
```

One line, back to yesterday. For this Kubernetes keeps the last five versions.

But careful: it only brings back the *program*, not the *data*. If the new version has deleted a column of the database, the old one will not find it any more. So change the database in two steps: first add, later take away.

## Try it

What would you ask in the readiness probe of the copilot? Of the agent, which needs the backend, the copilot and two partners? What happens if the shipping partner is away, should the agent then say "not ready"?

## What goes wrong

- **Liveness is too impatient.** The program is busy for four seconds, the limit is three, and it is killed exactly when it has most to do.
- **Measuring wrongly.** In our first measurement variant 3 had errors as well. The reason: copies from the *preparation* were still stopping. Clean the table before you measure.
- **A long start without a startup probe.** Liveness kills the program before it has ever run, again and again.

## Remember

- Readiness: no visitors now. Liveness: restart. Two questions, two addresses.
- Liveness never asks the database.
- Five seconds of patience before the stop: from 67 errors to 0.

## Check yourself

**1. The database is away for a minute. What should readiness and liveness of the backend answer?**

<details>
<summary>Answer</summary>

Readiness: no, so that no visitors come. Liveness: yes, since a restart would not help and would only make the comeback harder.

</details>

**2. Why were there still 67 errors with a readiness probe?**

<details>
<summary>Answer</summary>

The old copies stopped before all doors had heard about it. Requests still arrived there. Waiting some seconds before the stop helps.

</details>

**3. The new version crashes at the start. What do the customers notice?**

<details>
<summary>Answer</summary>

Nothing, with `maxUnavailable: 0`. The new copy never gets ready, so the old ones stay.

</details>

Next: [Lesson 10.6, How much is enough?](06-how-much-is-enough.md)
