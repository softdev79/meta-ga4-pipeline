# Review of an infrastructure change

*For every pull request that touches Terraform. Ten minutes. Two people.*

**What changes, in one sentence:** ____ · **Why:** ____

## The plan

- [ ] The last line of the plan is copied into the pull request: ____ to add, ____ to change, ____ to destroy
- [ ] "to destroy" is 0, or it says here why not: ____
- [ ] No `must be replaced` at the database, at a disk or at an address
- [ ] No change that nobody can explain (drift?)

## Doors

- [ ] No new `0.0.0.0/0` for incoming traffic. If yes, reason and end date: ____
- [ ] No new star `*` in rights. If yes, why not smaller: ____
- [ ] No password, key or address of a person in the files

## Money

- [ ] Costs about ____ USD per month more. Agreed with: ____
- [ ] Everything has the labels `Project` and `Environment`

## The way back

- [ ] If it goes wrong, we do this: ____
- [ ] It was done first in: rehearsal / test place / nowhere, because ____
- [ ] Time of the change: ____ · Who watches: ____
