# Quiz: Module 11

Twenty questions. Answer aloud or on paper before you open the answer. With 15 right answers you are ready to go on.

## Plan and state

**1. What does `terraform plan` compare?**

<details>
<summary>Answer</summary>

Your files, the state (what Terraform remembers) and what is really there in AWS. (Lesson 11.2)

</details>

**2. The plan says "must be replaced" at the database. What does that mean?**

<details>
<summary>Answer</summary>

It would be deleted and built new, with everything in it. Stop, and find the line with "forces replacement". (Lesson 11.1)

</details>

**3. Why `for_each` and not `count` for a list of warehouses?**

<details>
<summary>Answer</summary>

With `count` the things have numbers. Take the first one out, and all others move up and would be changed. (Lesson 11.1)

</details>

**4. Name two reasons why the state does not belong into Git.**

<details>
<summary>Answer</summary>

Two people cannot write into it safely at the same time, and there can be secrets in it. (Lesson 11.2)

</details>

**5. How does a password stay out of the state?**

<details>
<summary>Answer</summary>

With an `ephemeral` value and a write-only argument (`_wo`). Terraform hands it over and forgets it. (Lesson 11.2)

</details>

## Network and data

**6. What makes a subnet private?**

<details>
<summary>Answer</summary>

Only its route table: it has no way to an internet gateway. (Lesson 11.3)

</details>

**7. Why do we have no NAT gateway, and when would you want one?**

<details>
<summary>Answer</summary>

It costs about 33 USD per month, and in our private streets nobody needs the internet. With servers in private subnets you need one, better one per zone. (Lesson 11.3)

</details>

**8. A second copy of the database is running. Somebody deletes all orders by mistake. Does the copy help?**

<details>
<summary>Answer</summary>

No, it deletes them as well at once. Only a backup helps. (Lesson 11.4)

</details>

**9. What is the most important rule for a cache?**

<details>
<summary>Answer</summary>

It may make the shop faster, but it must never be able to stop it. (Lesson 11.4)

</details>

**10. What does `sslmode=require` not check?**

<details>
<summary>Answer</summary>

Who is at the other end. For that you need `verify-full`. (Lesson 11.4)

</details>

## Server and release

**11. Which three things must live outside of a server so that you may throw it away?**

<details>
<summary>Answer</summary>

The data, the programs, and the knowledge how it was built. (Lesson 11.5)

</details>

**12. What does `http_put_response_hop_limit = 1` prevent?**

<details>
<summary>Answer</summary>

That a container on the server asks for the AWS rights of the server. (Lesson 11.5)

</details>

**13. Why must answers under `/api` never be kept by CloudFront?**

<details>
<summary>Answer</summary>

They belong to one person. The next visitor would see the data of the one before. (Lesson 11.6)

</details>

**14. How does GitHub get rights in AWS without a key?**

<details>
<summary>Answer</summary>

It writes a signed letter for each run. AWS checks repository and environment and lends out rights for one hour. (Lesson 11.7)

</details>

**15. What is wrong with `StringLike` and `repo:our-company/*`?**

<details>
<summary>Answer</summary>

Every repository of the company, every branch and every pull request could bring out releases. (Lesson 11.7)

</details>

**16. How do you go back to the release before?**

<details>
<summary>Answer</summary>

You bring out the old number, with the same script. Images and files never change, so it is still there. (Lesson 11.8)

</details>

**17. Why do you remove a database column only weeks after the release that no longer needs it?**

<details>
<summary>Answer</summary>

So that you can still go back. The old version needs the column. (Lesson 11.8)

</details>

## Money and decisions

**18. Which number do you give the CTO besides the monthly bill?**

<details>
<summary>Answer</summary>

The cost per order. Everybody can compare that with the value of an order. (Lesson 11.9)

</details>

**19. What must stand next to every price in a cost model?**

<details>
<summary>Answer</summary>

A source and a date. And at every guess, that it is one, and who knows better. (Lesson 11.9)

</details>

**20. What does EKS take off your hands, and what not?**

<details>
<summary>Answer</summary>

The control plane. Not the servers, the front door, the disks, the network rules, and three upgrades per year. (Lesson 11.10)

</details>

Next: [Module 12, Reliability](../12-reliability-ha-dr/README.md)
