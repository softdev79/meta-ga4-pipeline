# Lab 10.3: The helmsman

| | |
|---|---|
| **Time** | 3.5 hours |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | The images, [kubectl](https://kubernetes.io/docs/tasks/tools/), 4 GB of free memory, lessons 10.4 to 10.7 |
| **You learn** | A real Kubernetes on your laptop: wishes, healing, releases without errors, growing by itself |

## Step 1: A cluster in half a minute

```bash
./cluster.sh up
export KUBECONFIG=$PWD/.kubeconfig
./cluster.sh load
./cluster.sh deploy
```

```text
Open http://localhost:8088 and log in as priya with the password …
```

`load` is needed because the cluster cannot see the images of your Docker. To save typing: `alias k="kubectl -n meridian"`.

```bash
k get pods
k get deployments,services,ingress
```

## Step 2: It heals

Terminal 1: `k get pods -w`. Terminal 2: `k delete pod -l app=api`. Watch. How long does it take?

Now `k scale deployment dashboard --replicas=4`, then 0, then 2. What does the browser say at 0?

## Step 3: What if the database dies?

```bash
k exec db-0 -- psql -U meridian -Atc "select count(*) from orders"
k delete pod db-0
k get pods -w
k exec db-0 -- psql -U meridian -Atc "select count(*) from orders"
```

The same number? And look at the backend meanwhile: what do READY and RESTARTS say? It should become "not ready", but not restart. Why? (Lesson 10.5.)

## Step 4: A release, measured three times

```bash
./tools/release_test.sh
```

```text
1. No readiness probe, no waiting before the stop
2. With a readiness probe: no visitors before the new copy is ready
3. Also wait 5 seconds before the old copy stops
```

It takes about two minutes. Write down requests and errors for each one. On our computer it was 72, 67 and 0 errors. The exact numbers will be different for you, the picture should be the same.

## Step 5: Your own release

Change something you can see in the dashboard (`04-ops-dashboard/project/src`), for example a title. Then:

```bash
TAG=v2 ./build.sh dashboard
./cluster.sh load v2
k set image deployment/dashboard nginx=meridian/dashboard:v2
k rollout status deployment/dashboard
k rollout undo deployment/dashboard
```

## Step 6: The storm

Terminal 1: `k get hpa,pods -w`. Terminal 2:

```bash
export MERIDIAN_DEMO_PASSWORD=$(grep DEMO .env | cut -d= -f2)
python3 tools/knock.py http://127.0.0.1:8088 --seconds 90
```

When does it react, and when are the new ones ready? Stop the storm. When do they go home? Write down the times. In Module 7 you calculated what these seconds mean on Black Friday.

## Step 7: Knock at each door

```bash
./tools/who_can_talk.sh
k run test --image=meridian/backend:dev
```

`0 surprises` for the first one, and a refusal with four reasons for the second. Now add a rule yourself that lets the copilot reach the backend, and run the script again. What does it say? Then take it away again.

## You are finished when

- [ ] you have seen a pod come back that you had deleted
- [ ] the orders survived the death of the database
- [ ] you have your own numbers for three ways to release
- [ ] you know how many seconds your autoscaler needs

## If something does not work

| What you see | What to do |
|---|---|
| `ErrImageNeverPull` or `ErrImagePull` | `./cluster.sh load` is missing |
| `connection to the server localhost:8080 was refused` | `KUBECONFIG` is not set in this terminal |
| `prepare` fails with `field is immutable` | A Job cannot be changed: `k delete job prepare`, and once more. `deploy` does it for you |
| The hpa shows `<unknown>` | Wait a minute after the start, the numbers are being collected |
| The cluster does not start on Linux and speaks of cgroups | Your system uses the old cgroup v1. `K3S_OPTIONS="--kubelet-arg=fail-cgroupv1=false" ./cluster.sh up` |

## Clean up

Keep it for the next two labs. `docker stop meridian-k3s` gives you the memory back, `./cluster.sh up` starts it again.

Next: [Lab 10.4, Eight faults](lab-10-4-eight-faults.md)
