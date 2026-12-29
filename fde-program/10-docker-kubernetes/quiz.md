# Quiz: Module 10

Twenty questions. Answer aloud or on paper before you open the answer. With 15 right answers you are ready to go on.

## Boxes

**1. What is the difference between an image and a container?**

<details>
<summary>Answer</summary>

The image is the frozen recipe, the container a running copy of it. (Lesson 10.1)

</details>

**2. In which order do you copy packages and code into an image, and why?**

<details>
<summary>Answer</summary>

Packages first, code last. All layers after a change are built again, and code changes most often. (Lesson 10.1)

</details>

**3. Why does our `.dockerignore` begin with a star?**

<details>
<summary>Answer</summary>

Nothing gets in except what we name. So a new file with secrets stays outside, too. (Lesson 10.2)

</details>

**4. A container always needs ten seconds to stop and ends with 137. Why?**

<details>
<summary>Answer</summary>

A shell stands between Docker and the program and swallows the signal. Use the CMD with brackets. (Lesson 10.2)

</details>

**5. What does a two-stage build bring you?**

<details>
<summary>Answer</summary>

The tools for building stay outside. The image is smaller, and there is less to attack. (Lesson 10.2)

</details>

## The whole house

**6. What is the difference between "started" and "healthy" in `depends_on`?**

<details>
<summary>Answer</summary>

Started only means that the process exists. Healthy means that the health check has succeeded. (Lesson 10.3)

</details>

**7. Why did only 33 of 90 live messages arrive with three copies of the backend?**

<details>
<summary>Answer</summary>

Each copy only told its own visitors. News must go through something that all copies share. (Lesson 10.3)

</details>

**8. You delete a pod, and a new one appears. Why?**

<details>
<summary>Answer</summary>

The Deployment still wants this number of copies. Kubernetes compares wish and reality all the time. (Lesson 10.4)

</details>

**9. How does a Service find its pods?**

<details>
<summary>Answer</summary>

By their labels. If a label is misspelled, the list is empty, and everything looks green. (Lesson 10.4)

</details>

**10. Name a case in which you advise a client against Kubernetes.**

<details>
<summary>Answer</summary>

One website, few people, few releases. Compose or a simple service is cheaper and calmer. (Lesson 10.4)

</details>

## Staying alive

**11. What happens after a failed readiness probe, and what after a failed liveness probe?**

<details>
<summary>Answer</summary>

Readiness: no visitors, but no restart. Liveness: the container is restarted. (Lesson 10.5)

</details>

**12. Why must the liveness probe not ask the database?**

<details>
<summary>Answer</summary>

If the database is slow, all copies would be restarted at once, and a hiccup would become an outage. (Lesson 10.5)

</details>

**13. What brought the errors during a release from 67 to 0?**

<details>
<summary>Answer</summary>

The old copy waits five seconds before it stops, until all doors have heard about it. (Lesson 10.5)

</details>

**14. What do requests and limits mean?**

<details>
<summary>Answer</summary>

requests is reserved for sure. limits is the most that is allowed: above it memory kills, processor slows down. (Lesson 10.6)

</details>

**15. Why is an autoscaler not enough for a sale that starts at 10:00:00?**

<details>
<summary>Answer</summary>

It needs about half a minute to notice and to start copies. Start them before. (Lesson 10.6)

</details>

## Rules and truth

**16. Why does the copilot run with only one copy?**

<details>
<summary>Answer</summary>

It writes into a file. Two copies would disturb each other or know different things. (Lesson 10.7)

</details>

**17. You change a network rule and everything still works. Why do you restart one copy anyway?**

<details>
<summary>Answer</summary>

Open connections are not checked again. Only a new connection shows whether the rule is right. (Lesson 10.8)

</details>

**18. Is a Kubernetes Secret encrypted because it is written in base64?**

<details>
<summary>Answer</summary>

No, base64 can be read by anybody. Protect who may read it, and never put it into Git. (Lesson 10.8)

</details>

**19. How do you undo a release with GitOps?**

<details>
<summary>Answer</summary>

`git revert` and push. The program in the cluster does the rest. (Lesson 10.9)

</details>

**20. All pods are green and the website is down. Where do you look?**

<details>
<summary>Answer</summary>

At the road: `kubectl get endpointslices`, labels, network rules. (Lesson 10.10)

</details>

Next: [Module 11, AWS with Terraform](../11-aws-terraform/README.md)
