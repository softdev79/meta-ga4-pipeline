# ADR-001: The data leaves the network, nobody comes in

**Status:** accepted on 20 November 2026
**Who decided:** Harish Iyer, Meera Nair, the FDE team

## Context

All orders are in a SQL Server 2014 behind a firewall. There have been no security updates since July 2024. It runs the tills of 42 shops, so it must not get slower during the day. Harish allows no door from the internet. We need new and changed orders once a night, about 20,000 rows.

## Decision

We will run a small program on a Linux computer inside Meridian's network. It reads five views with a login of its own, only rows that are new since the last run, between 23:00 and 01:00. It opens an encrypted connection to the outside and puts the files into cloud storage. Nothing from outside opens a connection to the inside.

## Other ways that we looked at

| Way | Good | Bad | Why not |
|---|---|---|---|
| Open the firewall for the address of our cloud server | Fastest to build, nothing to install | An old server without updates is visible. One wrong rule and everybody sees it | Harish says no, and he is right |
| A VPN for the team | No port is open to the internet | We would be inside the whole network, much more than we need | Too big a key for a small door |
| A copy of the whole database every night | Simple | Two hours of work for the old server, exactly when it makes its backup | Too heavy, and it would copy all private data |
| Replace the old system | The problem would be gone | Eight months, and it was tried last year | Not our problem today |

## Consequences

- Good: no new hole in the firewall. Harish can stop everything by switching off one login or one computer.
- Good: a stolen password is useless from outside.
- Bad, and accepted on purpose: somebody must update and watch one more small computer.
- Bad, and accepted on purpose: the data is at most one day old. For "late today" that is enough.
- We decide again when somebody needs data that is younger than one hour.
