# Lab 10.5: Nobody touches the cluster

| | |
|---|---|
| **Time** | 3 hours |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | The running cluster, your own public copy of this repository on GitHub, lesson 10.9 |
| **You learn** | GitOps: a release is a commit, undo is a revert |

## Step 1: Fifteen lines

```bash
cat gitops/tiny-gitops.sh
kubectl config set-context --current --namespace=meridian
./gitops/tiny-gitops.sh https://github.com/YOUR-NAME/YOUR-REPO main PATH/TO/10-docker-kubernetes/project/k8s/overlays/local
```

```text
09:41:02  3fd25fb Add …  -> nothing to do
```

In a second terminal somebody is in a hurry: `kubectl -n meridian scale deployment dashboard --replicas=5`. Watch both. How long do the five live? Then stop it with Ctrl+C.

What happens if the repository cannot be reached? If the YAML is broken? Try to think of three reasons why you would not use this script in real life.

## Step 2: The real one

```bash
./gitops/flux.sh install
./gitops/flux.sh watch https://github.com/YOUR-NAME/YOUR-REPO main
./gitops/flux.sh status
```

```text
WHAT            READY   MESSAGE
GitRepository   True    stored artifact for revision 'main@sha1:…'
Kustomization   True    Applied revision: main@sha1:…
```

From now on this is a rule: **no more `kubectl apply`, `edit`, `scale`, `set`.** Only looking.

## Step 3: A release

Build a second version of the dashboard as in lab 10.3 (`TAG=v3`), and `./cluster.sh load v3`. Then change **only the file** `k8s/overlays/local/kustomization.yaml`:

```yaml
  - {name: meridian/dashboard, newTag: v3}
```

```bash
git commit -am "Dashboard v3: new title" && git push
./gitops/flux.sh now
```

(`now` only saves you the minute of waiting.) Look at the browser, then at `git log`. Everything an auditor asks for is there.

## Step 4: Undo

```bash
git revert --no-edit HEAD && git push && ./gitops/flux.sh now
```

Measure the time from the `push` to the old title. With us it was about twelve seconds.

## Step 5: Break it

Release a version that does not exist: `newTag: v99`. What does `flux.sh status` say after three minutes? What does the customer see? What do you do?

## Step 6: The whole way (if you like)

Copy `ci/release.yml` to `.github/workflows/` in your repository. Now each push to main tests, builds, sends the images to ghcr.io, and writes the new version into `overlays/registry`. Let Flux watch this folder: `./gitops/flux.sh watch https://github.com/… main registry`.

The images at ghcr.io are private at first. In GitHub: **your profile → Packages →** the image **→ Package settings → Change visibility**. Five times.

> [!NOTE]
> We tested Flux with a real cluster and a local Git server. The workflow is checked by tests of its parts, but it did not run as a whole on GitHub.

## You are finished when

- [ ] a change by hand was undone in front of your eyes
- [ ] you have released and gone back without touching the cluster
- [ ] you have written down what your team does at night when there is no time for a review

## If something does not work

| What you see | What to do |
|---|---|
| `authentication required` | The repository is private. For this lab make it public, or give Flux a key (its documentation: "Git repository, secret reference") |
| `path not found` | You started `flux.sh` outside of your repository, or the folder is not yet pushed |
| `status` stays on an old number | It is waiting for the last release to become healthy, up to three minutes. Do not delete anything now |
| `health check failed … prepare` | Delete the job by hand, once: `kubectl -n meridian delete job prepare` |

## Clean up

```bash
./gitops/flux.sh remove
./cluster.sh down
```

Next: [Lab 10.6, The harbour on AWS](lab-10-6-the-harbour-on-aws.md)
