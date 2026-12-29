# Lesson 10.8: Who may talk to whom?

*Reading: 10 minutes. You need: lessons 10.4 and 9.7.*

Meera looks at your drawing with seven boxes. "The agent reads letters from strangers," she says. "What if somebody talks it into something? Can it then reach the database?"

You want to say no. Then you remember: in a fresh Kubernetes **everybody can talk to everybody.** All pods, all rooms.

## First nobody

```yaml
kind: NetworkPolicy
metadata: {name: nobody}
spec: {podSelector: {}, policyTypes: [Ingress, Egress]}
```

`podSelector: {}` means all. Nothing in, nothing out. Now nothing works any more, and that is the right place to start. After this each connection is one line that has a reason:

```yaml
metadata: {name: to-db}          # only the backend. Not the agent!
spec:
  podSelector: {matchLabels: {app: db}}
  ingress: [{from: [{podSelector: {matchLabels: {app: api}}}], ports: [{port: 5432}]}]
```

"To `db` may come: `api`, on port 5432." The agent is not in the list. It must ask the backend, and the backend checks each rule: who are you, may you do that, is the sum allowed? That is the second wall behind the one from Module 6.

Two things that everybody forgets: a connection needs **both** permissions, out on one side and in on the other. And without the rule `names`, nobody may ask the DNS, so `db` means nothing any more.

## Do not believe it, knock

```bash
./tools/who_can_talk.sh
```

![Who can talk to whom](../images/talk.png)

```text
from / to api        dashboard  copilot    agent      partners   gateway    db         internet
api       .          -          -          -          -          -          open       -
copilot   -          -          .          -          -          open       -          -
agent     open       -          open       .          open       open       -          -
gateway   -          -          -          -          -          .          -          -
0 surprises
```

The script goes into each pod and really knocks at each door. Read the line of the agent: db is `-`. Now you can answer Meera, and you can show it to her.

Look at the last column, too. **Nobody can get to the internet.** A thief who steals 200,000 addresses must take them somewhere.

(The gateway has no way out here, since it works with pretended models. When it uses real ones, it gets exactly this one permission. That was the promise of lesson 8.1: only one door to the AI.)

## The trap of the open connection

A true pattern, and it is ticket 8 in the lab. On Friday evening somebody makes a rule stricter and mistypes the port: 5433. All goes on working, all weekend. On Monday a pod is restarted, and nothing works any more.

Rules are only asked when a connection is **opened**. The old ones were still open. So after each change: **restart one copy and see if it comes back.** On Friday, not on Monday.

## May this pod exist at all?

Somebody starts a pod as root, only for a quick test:

```text
$ kubectl -n meridian run test --image=...
Error from server (Forbidden): pods "test" is forbidden: violates PodSecurity "restricted:latest":
allowPrivilegeEscalation != false, unrestricted capabilities, runAsNonRoot != true, seccompProfile
```

A guard at the door of the room. One line on the namespace, and four mistakes are not possible any more:

```yaml
pod-security.kubernetes.io/enforce: restricted
```

And `automountServiceAccountToken: false`: by default, each pod gets a key to Kubernetes itself. Our programs never talk to Kubernetes, so they do not need a key.

## Secrets that are not so secret

A `Secret` in Kubernetes is written in base64. That looks encrypted, but it is only another alphabet:

```bash
echo bWVyaWRpYW4tZGVtbw== | base64 -d
```

Whoever may read Secrets reads your passwords. So:

- **Never into Git.** We create it from `.env`, beside of Git.
- **Few people** may read them. Seeing pods and seeing Secrets are two different rights.
- **Encrypted on the disk** of the cluster: k3s does it with `--secrets-encryption`.
- In large companies they come from a safe outside (AWS Parameter Store or Secrets Manager, Module 11).

## One hop to the crown

On AWS each server can ask at a special address for its own rights: "Who am I? Give me my key." A container on this server can ask the same question, and would get the rights of the whole server. In our template stands:

```yaml
MetadataOptions: {HttpTokens: required, HttpPutResponseHopLimit: 1}
```

The answer may travel only one step. A container is two steps away. You will see in Module 13 how much damage this address can do, on a portal that does not protect it.

## Try it

Look at `k8s/base/network.yaml` and find out: which rule allows the partners to call the backend, and why do they need it? (Think of the webhook in Module 6.) What would be missing if you deleted it?

## What goes wrong

- **You write a second rule that forbids.** There is none. Rules can only *allow*. We once added a second "nobody" in Module 12 and wondered why nothing changed.
- **The cluster ignores the rules.** Some network plugins do not support them, without a word. So knock.
- **A rule for everybody in the namespace `kube-system`** instead of only for the front door.

## Remember

- By default everybody can talk to everybody. Begin with "nobody".
- Knock, do not believe. And restart one copy after each change.
- base64 is an alphabet and no lock.

## Check yourself

**1. The agent was talked into something bad. Why can it still not read the database?**

<details>
<summary>Answer</summary>

The rule for the database only lets the backend in. The agent must ask the backend, which checks its rights.

</details>

**2. A rule is wrong, but everything works for two days. How can that be?**

<details>
<summary>Answer</summary>

Existing connections stay open. The rule is only asked when a new one is opened, for example after a restart.

</details>

**3. Somebody has put a Secret into Git, "it is encoded, after all". What do you do?**

<details>
<summary>Answer</summary>

base64 can be read by anybody. Change the password now, because it stays in the history of Git, and then find a better way.

</details>

Next: [Lesson 10.9, Git is the truth](09-git-is-the-truth.md)
