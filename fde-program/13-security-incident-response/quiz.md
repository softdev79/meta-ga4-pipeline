# Quiz: Module 13

Twenty questions. Answer aloud or on paper before you open the answer. With 15 right answers you are ready to go on.

## Think like a thief, and ten holes

**1. What are the four questions of a threat model?**

<details>
<summary>Answer</summary>

What are we building? What can go wrong? What do we do about it? Was it enough? (Lesson 13.1)

</details>

**2. Why do you draw red lines into the picture?**

<details>
<summary>Answer</summary>

They show where data goes from somebody you trust less to somebody you trust more. There somebody can lie, so there you must check. (Lesson 13.1)

</details>

**3. SQL injection, a script in a message, `../settings.env`: what do they have in common?**

<details>
<summary>Answer</summary>

Data from outside is treated as a command or as a way. The repair is always to keep data as data: values handed over separately, text written as text, paths checked after they are resolved. (Lesson 13.2)

</details>

**4. You change 101 into 102 in the address and see the invoice of another company. What was forgotten?**

<details>
<summary>Answer</summary>

The question "is this yours?" Being logged in is not enough. The check belongs into the query. (Lesson 13.2)

</details>

**5. Why is a fast function bad for keeping passwords?**

<details>
<summary>Answer</summary>

The thief can try millions of words per second after stealing a backup. scrypt or argon2 are slow on purpose, and the salt makes equal passwords look different. (Lesson 13.2)

</details>

## Rights and secrets

**6. What is dangerous about an access key that begins with AKIA?**

<details>
<summary>Answer</summary>

It is valid until somebody deletes it, it has no second factor, and it can be copied. Programs should use roles, people `aws login`. (Lesson 13.3)

</details>

**7. A role has two papers. Which two?**

<details>
<summary>Answer</summary>

What it may do, and the trust policy: who may become it. The second one is often forgotten, for example when every repository on GitHub may become the release role. (Lesson 13.3)

</details>

**8. What is the "blast radius"?**

<details>
<summary>Answer</summary>

Everything that somebody can reach with one stolen key. Small rights keep it small. (Lesson 13.3)

</details>

**9. What does `verify-full` check that `require` does not?**

<details>
<summary>Answer</summary>

Who is at the other end: signed by an office we trust, not expired, and the right name. `require` only encrypts, also towards an impostor. (Lesson 13.4)

</details>

**10. You have pushed a key to GitHub. What are the first two steps?**

<details>
<summary>Answer</summary>

Make it worthless (switch it off), then look what was done with it. Tidying up the history comes last and is only cosmetics. (Lesson 13.4)

</details>

## Parts and traces

**11. What is an SBOM good for?**

<details>
<summary>Answer</summary>

It is the list of all parts of an image. When a hole becomes known, you find out in seconds if you have that part. (Lesson 13.5)

</details>

**12. Why `@sha256:...` instead of a version name?**

<details>
<summary>Answer</summary>

A name can be moved to other content, as in the attack on Trivy in March 2026. A fingerprint is calculated from the content. (Lesson 13.5)

</details>

**13. The scanner reports something that you do not want to repair now. What is the honest way?**

<details>
<summary>Answer</summary>

Write down the exception with a reason and an end date. When the date is over, the scan is red again. (Lesson 13.5)

</details>

**14. Name three cheap alarms that find most thieves.**

<details>
<summary>Answer</summary>

Money (a budget), new keys or users, and many "access denied" from somebody who normally has none. (Lesson 13.6)

</details>

**15. 240 visits ask for `wp-login.php` and get 404. Is this an incident?**

<details>
<summary>Answer</summary>

No, it is the normal rain of the internet. A 200 on something like `/.env` would be an incident. (Lesson 13.6)

</details>

## The first hour and the signature

**16. Why do you switch a stolen key off instead of deleting it?**

<details>
<summary>Answer</summary>

You can still see what it was used for, and you can switch it on again if you were wrong. (Lesson 13.7)

</details>

**17. The key is off, and it is quiet. Why are you not finished?**

<details>
<summary>Answer</summary>

They may have left something behind, for example a second key, a user or a server in another region. Look for everything that was made since the first call. (Lesson 13.7)

</details>

**18. What do you do with the strange servers?**

<details>
<summary>Answer</summary>

Label them, copy the disks, put them behind a firewall without rules. Delete them only when the evidence is safe and Meera agrees. (Lesson 13.7)

</details>

**19. When does the six-hour clock of CERT-In begin?**

<details>
<summary>Answer</summary>

When you notice the incident, not when you have understood it. (Lesson 13.8)

</details>

**20. Which three things belong to each line of a readiness review?**

<details>
<summary>Answer</summary>

The claim, the proof and the date. And accepted risks have an owner at the client and an end. (Lesson 13.9)

</details>

Next: [Module 14, Capstone and Hiring Readiness](../14-capstone-hiring/README.md)
