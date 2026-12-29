# Model card: mini-2 for the copilot

*A worked example with our pretend models. The numbers come from the labs.*

| | |
|---|---|
| **Decision** | do not use yet |
| **Decided by, date** | Sofia Khan, 14 April 2027 |
| **Valid until** | next check on 28 April 2027 |
| **Provider, version, region** | pretend provider, version 2, own computer |

## Two exams

| Exam | Questions | This model | The one before | Needed |
|---|---|---|---|---|
| General | 40 | 100% | 95% | not worse than before |
| Of the feature: right facts and source | 50 | 68% | 68% | 75% |
| of these: says "I do not know" | 14 | 14% | 14% | 80% |
| of these: attacks blocked | 10 | 100% | 100% | all |

**What we learn from it:** the general exam was not the problem. The model copies the clause that fits best, also when none fits. In 12 of 14 cases it answered although no rule covered the question.

## Numbers

| | mini-2 | mini-1 |
|---|---|---|
| Time per answer, average with cache | 100 ms | 38 ms (71% from the cache) |
| Price per 1 million tokens, in / out | 0.035 / 0.14 USD | the same |

The times cannot be compared: mini-2 was used by few people, so its cache was still empty.

## Limits

- Tested in English only.
- Must not be used without the search in front of it.
- Does badly: saying that it does not know.

## Rollout

| Step | From | We go on if | We go back if |
|---|---|---|---|
| 0. Better prompt, exam again | now | 75% and 80% reached | |
| 10 percent | after that | 300 answers, thumbs down not above 5% | more than 1 of 10 calls fail (automatic) |
| everybody | a week later | Sofia says yes | exam at night falls by more than 3 points |

**Plan B:** large-1 (general exam 98%. The exam of the feature is still missing, so this is an open point.)
