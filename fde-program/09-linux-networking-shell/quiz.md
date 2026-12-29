# Quiz: Module 9

Twenty questions. Answer aloud or on paper before you open the answer. With 15 right answers you are ready to go on.

## The server

**1. You are on an unknown server for the first time. What do you not do for the first ten minutes?**

<details>
<summary>Answer</summary>

Change anything. You only read, and write a page. (Lesson 9.1)

</details>

**2. `ss -tlnp` shows `0.0.0.0:9000`. What does it mean?**

<details>
<summary>Answer</summary>

A program on port 9000 takes connections from everybody, not only from this computer. (Lesson 9.1)

</details>

**3. A command ends with the exit code 0. What does this mean, and who reads it?**

<details>
<summary>Answer</summary>

It worked. Mostly other programs read it: scripts, timers, pipelines. (Lesson 9.1)

</details>

**4. How do you find the five visitors with the most requests in a web log?**

<details>
<summary>Answer</summary>

`cut -d' ' -f1 access.log | sort | uniq -c | sort -rn | head -5` (Lesson 9.2)

</details>

**5. What do you lose if you leave out `sort` before `uniq -c`?**

<details>
<summary>Answer</summary>

Equal lines that do not follow each other are counted separately. The numbers are wrong, without a warning. (Lesson 9.2)

</details>

## Rights and services

**6. What does 640 mean, and for which kind of file is it good?**

<details>
<summary>Answer</summary>

Owner reads and writes, the group reads, others nothing. Good for settings that a service must read. (Lesson 9.3)

</details>

**7. A user has the number 0 but is called "support2". What may they do?**

<details>
<summary>Answer</summary>

Everything. For Linux only the number counts, and 0 is root. (Lesson 9.3)

</details>

**8. Why should each program have its own account?**

<details>
<summary>Answer</summary>

If somebody takes over the program, they only have the rights of this account. (Lesson 9.3)

</details>

**9. What does systemd do when the shop has crashed five times in a minute, and why?**

<details>
<summary>Answer</summary>

It stops trying (with StartLimitBurst=5). A restart does not repair such a problem, a person must look. (Lesson 9.4)

</details>

**10. What is the difference between `systemctl enable` and `systemctl start`?**

<details>
<summary>Answer</summary>

`enable` is for the next start of the server, `start` is for now. `enable --now` does both. (Lesson 9.4)

</details>

## The network

**11. How many addresses are in 10.20.1.0/24, and what is 0.0.0.0/0?**

<details>
<summary>Answer</summary>

256. And 0.0.0.0/0 means all addresses in the world. (Lesson 9.5)

</details>

**12. A database in a private subnet can load updates, but nobody can reach it. How does it work?**

<details>
<summary>Answer</summary>

NAT: the router puts its own address on outgoing packets and gives only answers back inside. (Lesson 9.5)

</details>

**13. "Connection refused" at once, or "timed out" after a long time. What is the difference?**

<details>
<summary>Answer</summary>

Refused: the computer is there, nobody listens at this port. Timed out: somebody throws the packets away, or the way is wrong. (Lesson 9.6)

</details>

**14. Name the seven questions for a broken connection in order.**

<details>
<summary>Answer</summary>

Address, way, does it answer, name, does a program listen, does the port open, does the program answer sensibly. (Lesson 9.6)

</details>

**15. Small pages load, large ones hang. What is a likely reason?**

<details>
<summary>Answer</summary>

A smaller packet size (MTU) on the way, while the ICMP message about it is blocked. (Lesson 9.6)

</details>

## Safe at night

**16. How do you protect yourself when you change a firewall over SSH?**

<details>
<summary>Answer</summary>

An undo that starts by itself, and a second terminal to test it while the first one stays open. (Lesson 9.7)

</details>

**17. What does "idempotent" mean for a script that sets up servers?**

<details>
<summary>Answer</summary>

Running it a second time changes nothing and does no harm. (Lesson 9.7)

</details>

**18. What do the parts of `set -euo pipefail` do?**

<details>
<summary>Answer</summary>

Stop at an error, refuse unset variables, and also notice an error in the first part of a pipe. (Lesson 9.8)

</details>

**19. When is a backup worth something?**

<details>
<summary>Answer</summary>

When it was restored and checked. And when a thief on the server cannot delete it. (Lesson 9.9)

</details>

**20. The timer was switched off by mistake. No job runs, so no job fails. How do you find out?**

<details>
<summary>Answer</summary>

A second check asks if the newest backup is not too old. You must watch for silence, too. (Lesson 9.9)

</details>

Next: [Module 10, Docker and Kubernetes](../10-docker-kubernetes/README.md)
