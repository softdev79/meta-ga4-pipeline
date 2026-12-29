# Lesson 10.9: Git is the truth

*Reading: 10 minutes. You need: lesson 10.4.*

Tuesday. The copilot is strange. "Did anybody change something?" Silence in the channel. Finally Kavya's colleague: "On Thursday I did a `kubectl edit`, only the memory, it was urgent."

In the file it says 200, in the cluster 400. At the next release it will be 200 again, and the problem will be back, and nobody will understand it.

When ten people have the keys, nobody knows any more what is true. The answer has become a movement with its own name: **GitOps**.

## One truth

![GitOps](../images/gitops.png)

- **In Git stands how the cluster should look.** All of it.
- **A small program in the cluster** looks into Git every minute, compares, and repairs each difference.
- **Nobody else** changes anything. People have no keys to the cluster any more. They have a keyboard and a review.

You know the principle. Kubernetes compares the wish with reality. GitOps compares Git with the wish. The same loop, one floor higher.

## In fifteen lines

To see that there is no magic in it, we wrote it ourselves: `gitops/tiny-gitops.sh`. Its heart is this:

```bash
while true; do
  git fetch && git reset --hard FETCH_HEAD
  kubectl diff -k "$path" || kubectl apply -k "$path"
  sleep 10
done
```

Somebody types `kubectl scale --replicas=5`. Four seconds later there are two again. It was not in Git.

In real life you take **Flux** or **Argo CD**. They do the same, but they can also wait until all is healthy, delete what is no longer in Git, and tell you what is going on.

## What you get

**A release is a commit.** Who, when, what, why, checked by whom: it is all in there, for free. The auditor smiles.

**"Undo" is `git revert`.** We measured it with Flux, while visitors were clicking: the new version was there after **11.6 seconds**, and back again after **11.8 seconds**. 3,576 visits, no error.

**The cluster is gone?** A new one, "look there", and in some minutes everything is as it was. (Except for the data. Lesson 9.9!)

**No keys outside.** The normal way: the build server has a key to the cluster and pushes. If somebody breaks into the build server, they have the cluster. With GitOps the cluster *pulls*. Nobody outside needs a key.

## The way of a change

1. You change the code, open a pull request, a colleague looks at it.
2. **Merge.** The pipeline runs the tests, builds images, and sends them to the registry, with the number of the commit.
3. It writes the new number into `overlays/registry/kustomization.yaml` and commits this.
4. Flux sees the commit, and Kubernetes changes one copy after the other.
5. Nobody has touched the cluster.

You find it in `ci/release.yml`: 40 lines, with a comment for each decision. For example, "never two releases at the same time", or "no release with a red test".

## What does not belong into Git

- **Secrets.** They are there before Flux, made from outside. In larger companies a program fetches them from a safe.
- **The number of copies**, if an autoscaler decides (lesson 10.6). Otherwise Flux and the autoscaler fight, and both win every two minutes.
- **Data.**

## When it burns

"But at night I cannot wait for a review!" A fair question. There must be a way for emergencies: you tell Flux to pause (`suspend`), repair by hand, and **bring the change into Git the next morning**, then you let it go on. If you forget the last step, Flux undoes your repair at breakfast.

Agree on this before it burns. Write it into the runbook.

## Try it

Which three things on your own computer would you like to have in Git, so that you can set up a new laptop in an hour? Many people have a small repository named `dotfiles` for it.

## What goes wrong

- **You delete things while Flux is waiting.** It waits up to three minutes for the last release to become healthy, and does nothing else during this time. It looks as if it were asleep.
- **`prune: true` and a folder that you move.** For Flux everything has been deleted. So it deletes it.
- **`apply` repairs only what it wrote itself.** We learned this the hard way: somebody *adds* a variable with `kubectl set env`, and it survives each repair, since the file says nothing about it.

## Remember

- What is in Git is true. Everything else gets repaired.
- A release is a commit, undo is a revert.
- The cluster pulls. Nobody outside needs its keys.

## Check yourself

**1. Somebody changes a value by hand in the cluster. What happens with GitOps?**

<details>
<summary>Answer</summary>

The program sees the difference to Git and sets it back after a short time.

</details>

**2. Why is "the cluster pulls" safer than "the pipeline pushes"?**

<details>
<summary>Answer</summary>

No key to the cluster lies on the build server or on laptops. Whoever breaks in there does not have the cluster.

</details>

**3. What must you do after a repair by hand at night?**

<details>
<summary>Answer</summary>

Write the change into Git before you switch the comparison on again. Otherwise your repair is undone.

</details>

Next: [Lesson 10.10, Three commands](10-three-commands.md)
