# Lesson 11.10: The big one

*Reading: 9 minutes. You need: lessons 11.5 and 11.9.*

"Why do we have this k3s?" asks Daniel. "At my old company we had EKS. Everybody has EKS."

"Everybody has it" is not a reason. But "I do not like it" is not a reason either. Let us look.

## What EKS is

Kubernetes has two halves. The **control plane** is the helmsman: it keeps the wishes and compares. The **nodes** are the ships that carry the containers.

With k3s, everything is on our one server. With **Amazon EKS**, AWS runs the helmsman for you, in three zones, day and night. You never see him. You only bring the ships.

![k3s or EKS](../images/eks.png)

## What it costs

- **0.10 USD per hour for the helmsman alone**, so 73 USD per month. Without a single container.
- If your version becomes old, six times as much, until you upgrade. AWS brings out about three versions per year, so there is always work.
- It is not part of the free offers. Whether an account on the Free plan may start it at all, we could not confirm. Try it in the optional lab, and look at your credits.

## What you get, and what is missing

You get a helmsman who survives a zone, and with whom you can grow to thousands of nodes. For a bank with 40 teams there is no question.

But an empty EKS cluster is emptier than people think. Many things that k3s brings are missing, and you add them yourself:

| k3s had it | EKS |
|---|---|
| Network between the pods | a plugin, and it must be there **before** the first node |
| Front door | none. A load balancer, or your own |
| Disks | a driver, with AWS rights |
| Network rules | **off**, until you switch them on |

The last line is nasty. Kubernetes accepts your `NetworkPolicy` files, shows them, and says nothing. But nobody obeys them. A rule that nobody checks is only a wish. So test it with `who_can_talk.sh` from Module 10.

## Rights for one pod

There is one thing that EKS does better. The driver for the disks needs AWS rights. The rest needs none. With **pod identity**, exactly this one pod gets them:

```hcl
resource "aws_eks_pod_identity_association" "disks" {
  namespace       = "kube-system"
  service_account = "ebs-csi-controller-sa"
  role_arn        = aws_iam_role.disks.arn
}
```

The rights belong to a program, not to a server. On our k3s server we solved it differently: containers get no rights at all, and only a script on the server has some.

## What you say to Daniel

A decision, on one page:

> **Today: k3s on one server.** 20 thousand orders per day, one team. The data is in RDS, the server is replaced in minutes. We accept that the shop stands still for these minutes if the server dies.
>
> **We go to EKS when one of these is true:** we need two servers all the time (Black Friday!), a second team wants to release by itself, or the standstill of some minutes costs more than 73 dollars per month plus the work.
>
> **What we prepare already:** the wishes are the same files. The change is some days, not some months.

For the normal month in our cost model we have already calculated with EKS and three servers. Do the numbers of lesson 11.9 fit to this text? Find the place where Daniel will ask.

This is the most important skill of this module, and no command is needed for it: **a decision, with the moment at which it becomes wrong.**

## One trap at the end

Kubernetes can order things at AWS itself: disks, load balancers. Terraform does not know them. If you now type `terraform destroy`, they stay, and cost money, and sometimes they even block the deletion of the network. So: **first empty the cluster, then `destroy`.** Our script `deploy.sh down` does it, and counts what is left.

## Try it

Write the page for Daniel for a different client: a hospital group, 12 hospitals, one application, two developers, "must never stand still". Which way do you take, and when is it wrong?

## What goes wrong

- **Kubernetes for the CV.** The client pays for years for what you wanted to learn.
- **Nobody plans the upgrades.** Three times a year, each time one or two days.
- **The control plane is open for the whole internet.** That is the default. In our files, only your own address may talk to it.

## Remember

- EKS takes the helmsman off your hands, not the ships.
- 73 USD per month and three upgrades per year are the price.
- Every decision needs a sentence "this becomes wrong when …".

## Check yourself

**1. You have moved to EKS and copied your network rules. What do you check?**

<details>
<summary>Answer</summary>

Whether somebody obeys them. The network plugin must have network rules switched on. Test a connection that must *not* work.

</details>

**2. Why do the disks survive a `terraform destroy`?**

<details>
<summary>Answer</summary>

Kubernetes ordered them, not Terraform, so they are not in the state. Delete the namespace first.

</details>

**3. A start-up with one application and two developers asks for EKS. What do you ask back?**

<details>
<summary>Answer</summary>

What should it be able to do that you cannot do today? How long may you stand still, and who does the upgrades? Often one server with containers, or a simpler service like Amazon ECS, is enough.

</details>

You have finished the lessons. Go on with the [labs](../labs/) and then the [project](../project/README.md).
