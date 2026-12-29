# Lesson 10.6: How much is enough?

*Reading: 9 minutes. You need: lesson 10.4.*

"How much memory does your service need?" asks Harish. "No idea," you say, "four gigabytes?" He looks at the price list. You look at the numbers:

```text
$ kubectl top pods
NAME                         CPU    MEMORY
agent-58cdf8f947-fxrtt       67m    83Mi
api-7fc74cd644-6x5gd         68m    76Mi
copilot-c4c4cdb66-rvftp      20m    43Mi
dashboard-6fc86b4b78-8bvbd   5m     5Mi
db-0                         19m    36Mi
```

The whole of Meridian, less than half a gigabyte. Never guess. Measure, and then add some air.

(`m` is a thousandth of a processor: 68m are 6.8 percent of one.)

## A table and a wall

```yaml
resources:
  requests: {cpu: 150m, memory: 160Mi}
  limits:   {memory: 320Mi}
```

![Requests and limits](../images/resources.png)

**requests** is a table reservation. "I certainly need this much." Kubernetes only puts a pod on a server where this is still free, and keeps it free, whether you use it or not. Ask for too much, and you pay for empty chairs. Ask for more than any server has, and the pod waits for ever: `Pending`.

**limits** is a wall. More is not possible. What happens at the wall depends on what it is:

- **Memory:** the program is killed. `OOMKilled`, exit code 137. Hard, but honest: memory cannot be shared.
- **Processor:** the program is slowed down. It is not told, it only gets slow, and you search for a week.

That is why we have a wall for memory, and **none for the processor**. If something is free on the server, everybody may use it. If not, the reservation counts, and each one gets their share.

## More work, more hands

Black Friday. In Module 7 you calculated how many copies are needed. Now a machine does it, the **HorizontalPodAutoscaler**:

```yaml
minReplicas: 2
maxReplicas: 6
metrics: [{type: Resource, resource: {name: cpu, target: {type: Utilization, averageUtilization: 70}}}]
```

"Between two and six, so that each uses about 70 percent of its reservation." We sent a storm:

```text
  0 s   2 copies   cpu: 43%/70%
 35 s   2 → 6      cpu: 504%/70%
 40 s   6 ready    11,233 requests, 0 errors
```

It works. And do you see the 35 seconds? The machine first has to notice it, measure, decide, start. When the sale begins at 10:00:00, all the customers are there at 10:00:01. **An autoscaler is for waves, not for walls of water.** For a planned moment you start the copies the evening before. That is why Module 7 also needed queues and buffers.

Downwards it is slow on purpose: two minutes of calm before anybody is sent home. Otherwise you have a yo-yo.

## Who decides about the number?

A trap that we walked into. In the file stood `replicas: 2`, and the autoscaler had raised it to 6. Then somebody released a new version. `apply` reads the file: "Two!" Four copies are gone, in the middle of the storm.

**Only one may decide.** If there is an autoscaler, the line `replicas` is not in the file. Look at `k8s/base/api.yaml`, there is a comment about it, so that nobody "repairs" it.

## Do not take everybody away at once

Harish updates a server and moves all pods away from it. By chance both copies of the backend are standing on it. Two small lines help:

- **PodDisruptionBudget** `minAvailable: 1`: "You may take one away, but never the last one."
- **topologySpreadConstraints**: "Please on different servers, if there are several."

This protects from planned work. Nothing asks when the power fails, and that is a topic of Module 12.

## Try it

A service uses 40 MB on normal days and 90 MB at noon. Which request, which limit? And what do you say to the colleague who writes `cpu: 64` instead of `64m`? (It is fault 7.)

## What goes wrong

- **No numbers at all.** One pod with a leak eats the memory of the whole server, and the kernel kills somebody, maybe the database.
- **You raise the limit each time it is killed.** Look first if the memory grows without end. Then it is a leak, and no wall is high enough.
- **The autoscaler without requests.** 70 percent of what? It does nothing and says `<unknown>`.

## Remember

- requests: the reserved table. limits: the wall.
- Too much memory: killed, 137. Too much processor: only slow.
- An autoscaler needs about half a minute. For known moments be early.

## Check yourself

**1. A pod has the status `Pending` for an hour. What do you look at?**

<details>
<summary>Answer</summary>

`kubectl describe pod`: probably no server has as much free as it requests. Often it is a typing mistake such as 64 instead of 64m.

</details>

**2. Exit code 137. What happened?**

<details>
<summary>Answer</summary>

The program was killed (128 + 9). If the reason is OOMKilled, it wanted more memory than its limit.

</details>

**3. Why is there no `replicas` in our file for the backend?**

<details>
<summary>Answer</summary>

The autoscaler decides about the number. A number in the file would undo its decision at each release.

</details>

Next: [Lesson 10.7, Things that remember](07-things-that-remember.md)
