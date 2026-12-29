# Lesson 10.4: Say what you want

*Reading: 11 minutes. You need: lesson 10.3.*

Compose is wonderful for one computer. But what if this computer breaks at 02:40? And for Black Friday we need more than one. Who decides which container runs where? Who notices that one is dead?

"I do," says Harish. "That is my life."

**Kubernetes** is a colleague who does nothing else, day and night. The word is Greek and means helmsman, the one who steers the ship.

## The one idea

You do not give orders. You write down a **wish**:

> "I want two copies of the backend, version `3fd25fb`, each with 160 MB."

Kubernetes compares wish and reality, all the time. Is one missing? It starts one. Is there one too many? It stops one. This is called a **control loop**, and the thermostat on your wall works in the same way: you set 22 degrees, and you do not care how.

![Wish and reality](../images/loop.png)

We try it. We delete both copies of the backend:

```text
$ kubectl delete pod -l app=api
$ kubectl get pods -l app=api
NAME                   READY   STATUS        AGE
api-7fc74cd644-6x5gd   1/1     Terminating   8h
api-7fc74cd644-9bwp8   1/1     Running       3s
api-7fc74cd644-bt5zg   1/1     Terminating   8h
api-7fc74cd644-rslmr   1/1     Running       3s
```

Three seconds later there are two new ones. Nobody was called. This is also the reason why beginners get angry: "I delete it, and it comes back!" Of course. You have not changed the wish.

## The words

You need seven for the beginning:

| Word | Is | In our house |
|---|---|---|
| **Node** | a computer in the cluster | your laptop, or an EC2 server |
| **Pod** | one running copy, with its own address | `api-7fc74cd644-9bwp8` |
| **Deployment** | the wish: "always two of these, this version" | `api` |
| **Service** | a fixed name in front of changing pods | `http://api:8000` |
| **Ingress** | the door from outside, sorts by address | `/api`, `/copilot`, `/` |
| **ConfigMap, Secret** | settings, and secret ones | `COPILOT_URL`, passwords |
| **Namespace** | a room for things that belong together | `meridian` |

Why do we need a Service? Pods die and are born, each with a new address. Nobody wants to know them all. The Service has one name, and it finds its pods by a **label**: "everybody who wears the sign `app: api`."

This is the glue of Kubernetes: signs. If there is a typing mistake in the sign, everything is green and nothing works. It is fault 6 in lab 10.4, and the nastiest one.

## The way of a click

![How a request finds its way](../images/cluster.png)

Browser → Ingress looks at the address (`/api/orders`) → Service `api` → one of the healthy pods. The answer goes back the same way.

## Read a wish

```yaml
apiVersion: apps/v1
kind: Deployment
metadata: {name: dashboard}
spec:
  replicas: 2
  selector: {matchLabels: {app: dashboard}}
  template:
    metadata: {labels: {app: dashboard}}
    spec:
      containers:
        - name: nginx
          image: meridian/dashboard:3fd25fb
          ports: [{containerPort: 8080}]
```

From the outside to the inside: *a Deployment* with the name *dashboard*, that wants *two* pods. They are recognized by the sign `app: dashboard`. And this is how one looks (*template*): one container, this image, this port.

Nobody writes this from memory. You copy one, change it, and ask: `kubectl explain deployment.spec.replicas`.

## Same files, different places

On your laptop the images are called `meridian/backend:dev`, on AWS differently. Two sets of files? No: they would differ in a week. **Kustomize** (built into kubectl) has a base and, on top of it, thin sheets with only the differences:

```text
k8s/base/                 everything, once
k8s/overlays/local/       "the tag is dev"
k8s/overlays/registry/    "the images come from ghcr.io"
```

```bash
kubectl apply -k k8s/overlays/local
```

`apply` means: here is my wish. Run it twice, and the second time nothing happens. You know that from Module 9.

## Do you need it?

An honest word, because the client will ask you. Kubernetes is a ship with a crew. **For one website with 40 requests per second you do not need it.** Compose on one server, or a service of AWS, is cheaper and quieter.

It is worth it when several teams release every day, when many services belong together, when servers may die without anybody waking up. Meridian has seven services, 42 stores and a Black Friday. And nearly each large client has it already. So you must be able to do it, and also to advise against it.

We use **k3s**, a small, complete Kubernetes. It needs a server for a few cents. EKS, the large one of AWS, costs 0.10 USD per hour just for the wheelhouse, before the first container runs. The files are the same.

## Try it

In the lab you have a cluster in half a minute. Set the wish of the dashboard to four copies (`kubectl scale`), then kill one, then set it to zero. What does the customer see each time?

## What goes wrong

- **You repair things by hand in the cluster.** The next `apply` sets it back. Change the file.
- **You are in the wrong cluster.** `kubectl` works with whatever it was last connected to. Look first: `kubectl config current-context`. People have deleted the shop because of this.
- **You learn 60 words before you start.** Seven are enough.

## Remember

- You write a wish. Kubernetes compares it with reality, for ever.
- A Service is a fixed name. It finds its pods by a sign.
- Small shop: you probably do not need it. Say so.

## Check yourself

**1. You delete a pod and it comes back. Why, and how do you really get rid of it?**

<details>
<summary>Answer</summary>

The Deployment still wants it. Change the wish: fewer replicas, or delete the Deployment.

</details>

**2. Why does the dashboard not simply use the address of a pod?**

<details>
<summary>Answer</summary>

Pods get a new address each time they start. The Service has a fixed name and sends requests to those that are healthy now.

</details>

**3. A client has one website and one developer. Do you recommend Kubernetes?**

<details>
<summary>Answer</summary>

No. It costs more care than it saves. A simple service or Compose on one server is enough.

</details>

Next: [Lesson 10.5, Two different questions](05-two-different-questions.md)
