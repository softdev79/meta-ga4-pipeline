# Lesson 10.10: Three commands

*Reading: 9 minutes. You need: lessons 10.4 to 10.8.*

"Kubernetes is broken," writes a colleague. It never is. Something *in* it is broken, and Kubernetes has already written down what. You only have to look in the right place.

## Look, ask, listen

```bash
kubectl get pods                       # look: who has a problem?
kubectl describe pod NAME              # ask: what does Kubernetes say about it? Read the end: Events
kubectl logs NAME --previous           # listen: what did the program say before it died?
```

With these three you find almost everything, and the column STATUS already tells you which one is next:

![What the status tells you](../images/status.png)

| STATUS | Means | Next |
|---|---|---|
| `ErrImagePull`, `ImagePullBackOff` | There is no such image: a typing mistake, or no key for the registry | `describe` |
| `CreateContainerConfigError` | A setting or Secret is missing | `describe`. There is no log, it never started |
| `CrashLoopBackOff` | It starts and dies, again and again | `logs --previous` |
| `OOMKilled` | Too much memory | `describe`, `top` |
| `Pending` | No server has a place for it | `describe` |
| `Running`, but `0/1` | It runs, but it says "not ready" | `describe`: which question, which answer? |
| all green, but it does not work | The road between them | labels, endpoints, network rules |

## An example

Ticket: "The agent is running, and its log looks healthy. But the page says *no available server*."

```text
$ kubectl get pods
agent-6f4788c67c-slcq4       0/1     Running
```

`0/1`. Running, but not ready. So nobody gets sent there. Why?

```text
$ kubectl describe pod agent-6f4788c67c-slcq4 | tail -3
Warning  Unhealthy  Readiness probe failed: HTTP probe failed with statuscode: 404
```

404: "I do not know this address." Kubernetes asks for `/health`, but the agent answers at `/agent/health`. The program is fine. The *question* is wrong. Two commands, 20 seconds.

## When everything is green

The nastiest case: all pods `1/1 Running`, no restarts, empty logs, and the website is down. Then the pods are fine and the road is not. Go along the way of a click (lesson 10.4):

```bash
kubectl get endpointslices            # which pods does the Service know?
```

If there is none behind `dashboard`, then the Service is looking for a sign that nobody is wearing: `app: dashbord`. Kubernetes does not complain about it. Perhaps you are just about to start such pods, how should it know?

## From inside

Is it the network, the name, the program? Test from where it hurts, as in lesson 9.6:

```bash
kubectl exec deploy/agent -- python -c \
  "import urllib.request as u; print(u.urlopen('http://api:8000/healthz').status)"
```

There is no `curl` in our images, on purpose. But there is Python. And if there is nothing at all in the image, you can lend it a toolbox for a while: `kubectl debug`.

**timeout** or **refused**? You know the difference by now. In Kubernetes a timeout is nearly always a NetworkPolicy.

## Before you search: what changed?

```bash
kubectl rollout history deployment/api
kubectl get events --sort-by=.lastTimestamp | tail
git log --oneline -5
```

Most problems are younger than the last release. If it began with it: **first back, then search.** Customers do not care about your curiosity. With `rollout undo` they can buy again in 20 seconds, and you have all the time in the world to look into it.

## How an answer sounds

Do not write: "OOMKilled, limits raised."

Write: "The copilot had too little memory since the release at 14:10 (24 MB instead of 200, a mistake in the file). Answers were away for six minutes. It is running again. I am adding a test that checks this number."

What, since when, what it meant for people, what now, and never again. Sofia understands this, and so does Daniel.

## Try it

Cover the right column of the table and say aloud what you would do. Then the lab: eight faults, and a stopwatch.

## What goes wrong

- **You read `logs` of the new pod.** It has just started and does not know anything. `--previous` shows the one that died.
- **You delete pods until it works.** Perhaps it helps. Then you have learned nothing, and it comes back on Friday.
- **You look only at pods.** Rules, Services, Secrets have events, too.

## Remember

- get, describe, logs --previous. In this order.
- All green and still broken: look at the road, not at the houses.
- First back, then search.

## Check yourself

**1. `CreateContainerConfigError`. Why does `kubectl logs` not help?**

<details>
<summary>Answer</summary>

The container was never started, so it could not say anything. `describe` shows which setting is missing.

</details>

**2. All pods are green, but the Service answers nothing. What do you check first?**

<details>
<summary>Answer</summary>

Whether the Service knows any pods: `kubectl get endpointslices`. An empty list means that the labels do not match.

</details>

**3. A release went wrong at 14:10. What do you do first?**

<details>
<summary>Answer</summary>

Go back to the last good version. Then search for the reason calmly.

</details>

You have finished the lessons. Go on with the [labs](../labs/) and then the [project](../project/README.md).
