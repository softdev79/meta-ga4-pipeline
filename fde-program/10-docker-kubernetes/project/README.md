# Project 10: One command

*Harish: "I give you an empty computer. You have one command. After that I want to see the shop. And then I pull the plug on something."*

You put a system in containers, bring it into Kubernetes, and prove that it survives. Take the whole of Meridian with **one service of your own**, or a completely different application of yours with at least three parts.

## What you hand in

```text
containers/
  images/          a Dockerfile and a .dockerignore for each service of your own
  compose.yaml     everything with one command
  k8s/             base and at least two overlays
  proof.md         five measurements, each with command and output
  decisions.md     five decisions, one paragraph each
  runbook.md       four situations (the template from Module 9)
  network.md       who may talk to whom, and the test
```

## Your own service

Something small and useful that fits into the shop. Three ideas:

- **label-printer:** takes an order number, returns a parcel label as a PDF or SVG
- **price-watch:** compares prices each night (a `CronJob`) and reports large differences
- **status-page:** a page for the stores: "Everything works" or "Payments are slow at the moment"

It needs: an image under 300 MB, not root, two health addresses, `/metrics`, a stop in under two seconds, and tests.

## The steps

**1. The box.** Write the Dockerfile without copying. Then compare with ours.

**2. The house.** Into `compose.yaml`: in the right network, with a wall for memory, with health conditions.

**3. The wish.** Deployment, Service, probes, requests, network rules in both directions. Extend `who_can_talk.sh` by your service.

**4. The gateway.** Prometheus already visits the gateway of Module 8. Connect the copilot to it, and build a panel for Grafana that Daniel understands: "What does an answer cost us today?"

**5. The proof.** Measure, do not claim:

| Claim | How do you prove it? |
|---|---|
| A release costs no customer anything | `knock.py` during a rollout |
| One dead copy is not noticed | delete a pod during `knock.py` |
| It grows by itself | how many seconds until the new ones are ready |
| A bad version stops by itself | release one |
| Nobody reaches the database except the backend | `who_can_talk.sh` |

**6. The way there.** GitOps with your repository. A release and an undo, with times.

**7. Pull the plug.** A friend breaks something with `kubectl` that they have thought of themselves. You have ten minutes and a runbook.

<details>
<summary>What Harish asks</summary>

- "Why not simply a server with Compose? It costs a quarter." (He is right to ask. When is it enough, and when not?)
- "What happens if the *server* dies, not the pod?" (With one node: everything is away. Say it before he finds out.)
- "Who wakes up when it breaks?"
- "What of it can I still understand if you leave?"

</details>

## How your work is judged

0 = missing, 1 = there, 2 = good. **12 of 16** is a good result, **14** is ready for an interview.

| Criterion | 2 points means |
|---|---|
| Images | Small, not root, not writable, exact versions, a changed line builds in seconds |
| Start | One command on an empty computer, tested by somebody else |
| Probes | Two different questions, and you can explain each one |
| Resources | Numbers from a measurement, not from a feeling |
| Network | Begins with "nobody", and a test proves it |
| Release | 0 errors measured, undo measured |
| Search | Your friend's fault found in ten minutes, with a clear report |
| Decisions | Among them one *against* something modern, with a good reason |

## If you want more

- **Two nodes.** Start a second k3s container as an agent and join it. Pull the plug on the first one.
- **A toolbox.** Turn your overlay into a Helm chart. When is it better than Kustomize?
- **Signed images.** Sign with `cosign` in the pipeline and let only signed ones start.
- **Smaller.** Bring the backend under 200 MB. What did you have to give up?

## What is in this folder

| | |
|---|---|
| `images/`, `build.sh` | Five Dockerfiles with comments, locked package lists |
| `compose.yaml`, `secrets.sh`, `compose/` | The whole system on one computer, with Prometheus and Grafana |
| `cluster.sh` | A real Kubernetes in one container |
| `k8s/` | All wishes: `base`, and overlays for laptop and registry |
| `tools/` | Measuring: live messages, releases, who can talk to whom |
| `broken/` | Eight faults to find |
| `gitops/`, `ci/` | Fifteen lines, Flux, Argo CD to compare, a release workflow |
| `aws/k3s.yaml` | The same cluster on EC2 |
| `tests/` | Checks of all files, and of all eight faults if a cluster is running |

```bash
pip install -r tests/requirements.txt
python -m pytest -q tests
```

Next: [the quiz](../quiz.md), then [Module 11](../../11-aws-terraform/README.md).
