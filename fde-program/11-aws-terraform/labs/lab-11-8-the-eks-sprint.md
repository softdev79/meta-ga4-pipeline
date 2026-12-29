# Lab 11.8 (optional): Kubernetes by Amazon

| | |
|---|---|
| **Time** | 3 hours, in one piece |
| **Cost** | about 0.20 USD per hour: 0.10 for the control plane, 0.10 for one server. **EKS is not part of the free offers** |
| **AWS services** | EKS, EC2, EBS, IAM, VPC, ECR |
| **You need** | A release from lab 11.4 in your registry, kubectl, [Helm](https://helm.sh/docs/intro/install/), lesson 11.10 |
| **You learn** | What EKS takes off your hands, and what not |

This lab is a choice. Everything else in the program works without it. Three hours cost about 60 cents. A forgotten cluster costs **about 145 USD per month**. So first set an alarm clock for "destroy".

> [!NOTE]
> We could not confirm whether an account on the Free plan may start EKS. If AWS refuses, you lose nothing: read the lesson, and do steps 3 and 5 with the cluster from Module 10. The files were tested with a pretend AWS (`python rehearse.py --eks`).

## Step 1: Build

```bash
cd eks-sprint
terraform init -backend-config=../live/backend.hcl
terraform apply -var my_address=$(curl -s https://checkip.amazonaws.com)/32
```

About 15 minutes. While you wait: find the order in `main.tf`. Why does the network plugin have to be there before the first server?

## Step 2: Meridian moves in

```bash
./deploy.sh up NUMBER
```

The number of a release from `../release.sh --list`. At the end a door opens on http://localhost:8088.

Compare `k8s/` with the files of Module 10. What was different? It is surprisingly little. That is the value of a standard.

## Step 3: Are the rules obeyed?

```bash
export KUBECONFIG=$PWD/.kubeconfig
kubectl -n meridian exec deploy/copilot -- python -c "import socket; socket.create_connection(('db', 5432), 3)"
```

It must fail (timeout). If it works, the network rules are only decoration. Look at `enableNetworkPolicy` in `main.tf`.

## Step 4: A server disappears

`-var nodes=2`, apply. Then terminate one of the two servers in the EC2 console. Who notices it? Who builds a new one? How long does it take, and what do the visitors see? Compare with your number from lab 11.5.

## Step 5: Write the page for Daniel

k3s or EKS for Meridian, with the moment at which the decision becomes wrong. Use the template `adr.md` from Module 7.

## You are finished when

- [ ] Meridian runs on EKS, or you know the message with which AWS refused
- [ ] You have tested a connection that must not work
- [ ] The page for Daniel has a sentence "This becomes wrong when …"
- [ ] **Everything is deleted**

## If something does not work

| What you see | What to do |
|---|---|
| `Unauthorized` or a timeout with kubectl | Your address has changed. Apply again with the new one |
| Pods are `Pending` | One server is full. `-var nodes=2` |
| `ImagePullBackOff` | The number does not exist in your registry |

## Clean up

In this order:

```bash
./deploy.sh down          # first Kubernetes gives back its disks
terraform destroy -var my_address=0.0.0.0/32
python ../../../tools/aws/leftovers.py
```

Next: the [project](../project/README.md)
