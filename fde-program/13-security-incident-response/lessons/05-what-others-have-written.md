# Lesson 13.5: What others have written

*Reading: 10 minutes. You need: images from Module 10.*

You wrote perhaps 3,000 lines for the backend. In its image are **125 parts** from other people: Debian, Python, libraries, libraries of the libraries. You wrote less than one percent of what runs there. The thief does not care who wrote the hole.

## Two lists

Somewhere in the world, somebody finds a hole in a library. It gets a number, a **CVE**, and a note from 0 to 10 for how bad it is. The author writes a new version. From that moment the hole is public, and programs start to search the internet for everybody who has not updated yet.

So you need two lists that somebody compares every day: *what do we have in there?* and *what has a known hole?*

The first one is called an **SBOM**, a list of parts, like the ingredients on a packet of biscuits:

```bash
./scan.sh parts
```

```text
125 parts, for example debian 13.8, adduser 3.152, apt 3.0.4, base-files 13.8+deb13u8
```

When the news says "a terrible hole in library X", other teams search for three days. You search in a file for three seconds.

The comparing is done by scanners: `pip-audit` for Python, `npm audit` for the dashboard, **Trivy** for whole images and for Terraform files. `./scan.sh all` runs all of them.

## Finding is easy, deciding is work

The first scan of a real client shows 400 lines. Nobody reads 400 lines. So sort them with three questions:

1. **Is there a repair?** If not, you can only wait or replace the part. We show only holes that can be closed today.
2. **Is it bad?** HIGH and CRITICAL first.
3. **Can anybody reach it?** A hole in a PDF library that no visitor can feed is not urgent.

Often a fourth question is the best: **do we need this part at all?** Our scanner found holes in `pip` inside the finished image. We did not update pip. We threw it out. A program that is not there has no holes.

For what remains there is an honest way. Do not switch the scanner off. Write down *that* you accept it, *why*, and *until when*:

```yaml
- id: AWS-0011
  statement: "No web application firewall in the labs, it costs money from the first hour. ..."
  expired_at: 2027-06-30
```

When the date is over, the scan becomes red again, and somebody has to think once more. An exception without an end is a hole with a nice name.

## The day the scanner itself was the thief

In March 2026 the thieves had a clever idea. Which program is allowed to read everything, in thousands of companies, automatically, every night? The security scanner. They stole a login of the Trivy project, published a poisoned version, and moved the names of old versions to a bad program. Who had written `trivy-action@v0.x` into the pipeline got the thief's code, without changing a single letter ([the project's own report](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23)).

![A name can be moved, a fingerprint cannot](../images/pinning.png)

A **name** (`:0.77.0`, `@v4`, `latest`) is a sign on a door. Somebody can hang it on another door. A **fingerprint** (`sha256:6c905f47...`) is calculated from the content. Change one letter, and it is another number.

So for everything that runs in your pipeline or with rights:

```bash
aquasec/trivy:0.77.0@sha256:6c905f47039ccead7e05e9c452b9a880e02d5a410d7eb6b70fa71fd9f7f54a36
```

In GitHub Actions you write the long number of the commit, with the version as a comment behind it. And now you see the price: with a fingerprint no update comes by itself. Tools like Dependabot make a pull request each week, and you read what changes. A few days of patience are healthy: poisoned versions are usually noticed within hours or days.

## Too many alarms, once again

When we first let the secret scanner read our own folder, it found **124 secrets**. All were false alarms, from build folders, downloaded packages and our own ignored `.env`. Then we let it read what is in *Git*:

```text
29 commits scanned.
no leaks found
```

The second question was the right one: what has left the house? You know this from Module 12. A scanner that cries 124 times for nothing is switched off by Friday.

## Try it

Look into `scan/accepted.yaml`. Choose one reason that you would not have accepted for a real client. What would the repair cost?

## What goes wrong

- **One scan before the go-live.** Holes are found every day in things that have not changed. Scan each night.
- **Always the newest, automatically, everywhere.** Then the poison comes by express. Update by pull request, with tests.
- **A package with a funny name.** `reqeusts` is not `requests`. Thieves publish typing mistakes. AI assistants also invent names, and somebody then registers them.

## Remember

- Know your parts. A list turns three days into three seconds.
- Throw out what you do not need.
- Pin with a fingerprint, accept with a reason and an end.

## Check yourself

**1. The scan has 60 findings, none can be repaired today. Do you stop the release?**

<details>
<summary>Answer</summary>

Not in general. Look at the critical ones: can a visitor reach them? If yes, replace the part or put a wall in front of it. The rest goes on the list, and the nightly scan tells you when a repair exists.

</details>

**2. Why does a colleague's `uses: some/action@v4` make you nervous?**

<details>
<summary>Answer</summary>

`v4` is a name that the owner, or somebody who stole the owner's login, can move at any time. The action runs with the rights of our pipeline.

</details>

**3. The news reports a hole in a library. What is your first command?**

<details>
<summary>Answer</summary>

A search in the lists of parts of all images: `grep -l NAME runs/parts-*.json`. First know *if* and *where*, then act.

</details>

Next: [Lesson 13.6, Would we notice?](06-would-we-notice.md)
