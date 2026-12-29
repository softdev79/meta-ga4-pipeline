# Lesson 8.8: Fifty thousand neighbours

*Reading: 11 minutes. You need: lesson 5.4 about vectors.*

The copilot searches in 80 pieces of text. Now Sofia wants all old conversations in it: 50,000 today, some millions in three years. "Then we need a vector database, don't we?"

You know the first answer by now: let us measure.

## Compare with all

The simplest way: take the question, compare it with **every** vector, keep the best ten. No clever idea at all.

```text
index                              build s     MB  ms per question   found of the true ten
exact: compare with all                0.0   25.6             0.97                    100%
```

One millisecond. For 50,000. Always the right ten. The model needs a second for the answer afterwards, nobody will ever notice this millisecond.

**Up to about 100,000 vectors you need nothing else.** No new database, no new bill. Most projects never get past this line.

## A map with roads

With 50 million it takes a second and 25 GB, and now you need a clever way. Three ideas:

**HNSW, the road network.** Each vector knows some neighbours. You start anywhere, always go to the neighbour that is closer to the question, and stop when nobody is closer. First on motorways, then on small streets. Very fast, but the roads need memory.

**IVF, the drawers.** Sort all vectors into 256 drawers beforehand. For a question open only the few drawers that fit best.

**PQ, the short version.** Do not keep each vector in full, only a rough description with 32 bytes.

```text
index                              build s     MB  ms per question   found of the true ten
exact: compare with all                0.0   25.6             0.97                    100%
HNSW graph, look at 10                 6.7   32.8             0.21                     92%
HNSW graph, look at 40                 6.7   32.8             0.08                    100%
IVF, open 4 of 256 drawers             0.5   26.1             0.05                     99%
IVF + PQ, 32 bytes per vector          4.2    2.3             0.08                     70%
the same, then rescore the top 100                            0.14                    100%
```

![Memory and quality](../images/index.png)

(Do not take the times below a tenth of a millisecond too seriously, they jump around. The first HNSW line should not be slower than the second.)

## What is the price?

Look at the last column. The clever ways are fast because they do **not** look everywhere. So sometimes they miss one of the true ten. This is called **recall**: how many of the right ones did we find?

Nobody tells you about it. No error, no warning. The answer is just a bit worse, and nobody knows why. That is why you measure it once with the exact search as the truth.

And the best line is the last one. Memory from 25.6 to 2.3 MB, and still 100 percent. How? First search the rough versions, take 100 candidates, then compare these 100 exactly. **Rough first, then exact.** You know this from Module 5, where a second look put the best clauses on top. You will meet this pattern again and again.

## Only what I may see

Now the mistake that is hardest to find. Kavya must not see the manager's rules. So: search ten, and throw away what she must not see.

```text
allowed for this role      filter after the search    ask for 5 times more   filter inside the search
50%                                       5.0 of 10              10.0 of 10                 10.0 of 10
20%                                       2.0 of 10               8.8 of 10                 10.0 of 10
5%                                        0.6 of 10               2.6 of 10                 10.0 of 10
1%                                        0.1 of 10               0.5 of 10                 10.0 of 10
```

![Ten results, or nearly none](../images/filter.png)

If she may see only 1 percent, then of ten results practically **none** is left. The copilot says "I do not know", although the answer was there. For Daniel, who may see everything, it works perfectly. That is why nobody finds this in a demo.

The filter belongs **inside** the search. Ask every product: "Do you filter before or after?" It is the best question you can ask in a sales talk.

## Which one do I take?

| You have | Take |
|---|---|
| up to 100,000 | exact search in memory, or in the database that you have anyway |
| up to some millions | an extension of your PostgreSQL (pgvector), or a service such as S3 Vectors |
| many millions, many questions per second | a special vector database, with somebody who looks after it |

And look at the minimum price. One of the well-known services costs some hundred dollars per month before the first question. For 80 clauses.

## Change the model, start again

A vector from one model has nothing to do with one from another. If you change the embedding model, you must calculate **all** of them again. Build the new index next to the old one, compare, then switch over, and keep the old one for a while. You know it: canary.

## Try it

```bash
python -m vectors bench
python -m vectors filter
```

It takes about half a minute. Which line would you take for Meridian, and which number would change your mind?

## What goes wrong

- **A vector database for 80 texts.** Another thing that can fail.
- **Recall was never measured.** "Since the move the answers are somehow worse."
- **The filter after the search.** Works for the boss, not for the others.

## Remember

- Up to 100,000 vectors: compare with all. It is exact and fast enough.
- Clever indexes miss something. Measure recall.
- The filter for permissions belongs inside the search.

## Check yourself

**1. What does "recall 92 percent" mean?**

<details>
<summary>Answer</summary>

Of the ten truly best results the index found 9.2 on average. The others are missing, without a message.

</details>

**2. How can a rough index with 70 percent recall become 100?**

<details>
<summary>Answer</summary>

Take many candidates from the rough search, for example 100, and compare only these exactly.

</details>

**3. The search works for managers, support gets "I do not know" too often. What do you check first?**

<details>
<summary>Answer</summary>

Whether the permissions are filtered after the search. Then few or no results remain for people with few rights.

</details>

Next: [Lesson 8.9, Watching the fleet](09-watching-the-fleet.md)
