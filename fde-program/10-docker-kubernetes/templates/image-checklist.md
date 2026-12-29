# Checklist for an image

*Service: ____ · Checked by ____ on ____*

| | Question | How to check | Yes? |
|---|---|---|---|
| 1 | Is the version of the base image fixed? | `FROM` has a number, not `latest` | |
| 2 | Do all packages have an exact version? | a locked list | |
| 3 | Is it free of secrets? | `docker history --no-trunc`, `find / -name ".env*"` | |
| 4 | Does it only contain what it needs to run? | two stages, `.dockerignore` begins with `*` | |
| 5 | Is it not root? | `docker run --rm IMAGE id` | |
| 6 | Can it live without writing? | `docker run --read-only --tmpfs /tmp IMAGE` | |
| 7 | Does it stop within two seconds? | `time docker stop`, exit code 0 | |
| 8 | Can somebody ask if it is healthy? | an address that asks what is necessary | |
| 9 | Does a changed line build in seconds? | change a comment, build | |
| 10 | Does the tag say which commit it is? | the number, and a label `revision` | |

**Size:** ____ MB. **Known holes** (scanner, Module 13): ____ high, ____ medium.

**Exceptions, with a reason and an end date:**
