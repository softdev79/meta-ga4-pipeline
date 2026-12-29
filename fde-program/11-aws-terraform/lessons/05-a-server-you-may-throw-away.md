# Lesson 11.5: A server you may throw away

*Reading: 10 minutes. You need: lessons 11.4 and 9.9.*

In Module 9 you met `shop-1`. Its admin had left, and nobody dared to touch it. It had a name, a history, and a yellow note.

People call this the difference between **pets and cattle**. A pet has a name, and when it is ill you sit next to it all night. Of cattle, you have a herd. It sounds hard, but for servers it is healthy: **a server that you may throw away is a server that you are not afraid of.**

## What must be true for it

![What is where](../images/throwaway.png)

Three things must not be on the server:

1. **The data.** It is in RDS.
2. **The programs.** They are in the registry, as images with a number.
3. **The knowledge how it was built.** It is in Terraform.

What stays is a Linux with Kubernetes that can be built by a script. We tried it: we threw the server away and let a new one come. **57 seconds** after its start it ran the same release, with the same 6,000 orders.

(That was the last part of the way, on our own machine. On AWS, the installation comes first, so count with several minutes.)

## The boot script

Every EC2 server can get a script for its first start. Ours does five things:

1. Install `curl` and the AWS library for Python.
2. Write down the release script.
3. Install k3s, in exactly the version that we tested.
4. Ask in Parameter Store: **which release ran before me?** Then start this one.
5. Leave a mark: "I am ready."

Number 4 is the idea that makes it work. The server does not know what it is. It asks.

And one line for your purse: the server switches itself off after four hours. A forgotten lab costs you half a dollar and not seventy.

## When a change means a new server

```hcl
user_data_replace_on_change = true   # another boot script means another server
```

A boot script runs only once. If you change it, the old server never hears of it. So we say honestly: new script, new server.

But then there is this:

```hcl
lifecycle {
  ignore_changes = [ami]   # Ubuntu brings out a new image every few weeks
}
```

We always take the newest Ubuntu. Without this line, one Thursday the plan would say `1 to destroy`, only because Ubuntu has published something. **You** decide when the server is renewed:

```bash
terraform apply -replace=module.server.aws_instance.this
```

## No key, no open door

Nobody logs in with SSH. There is no port 22 and no key that could be lost. If you must go in, you use **Session Manager**: AWS checks who you are, writes down that you were there, and opens a shell.

```bash
terraform output -raw open_a_shell
```

## The rights of the server

A server can have a **role**. With it, programs on the server may use AWS, without a password anywhere. Ours may do exactly this: fetch our images, read our releases, read the settings of our place, and write down one single value, the current release.

Now think like a thief. Somebody breaks into the copilot, which runs in a container on this server. Can they ask for the rights of the server? There is a famous address for it, `169.254.169.254`. Two lines close the way:

```hcl
metadata_options {
  http_tokens                 = "required"
  http_put_response_hop_limit = 1   # a container is one step further away
}
```

In 2019 a large American bank lost the data of 100 million people through an open door of this kind. In Module 13 you attack it yourself.

## Try it

Look at your own laptop as if it were a server. Which of the three things would be lost if it fell into a river today: data, programs, or knowledge?

## What goes wrong

- **"I quickly repaired it on the server."** The next server does not have the repair. Put it into the script.
- **The boot script fails, and nobody looks.** It writes a log: `/var/log/cloud-init-output.log`. This is always the first place to look.
- **Too many rights.** `AdministratorAccess` works at once. For the thief, too.

## Remember

- Data, programs and knowledge live outside. Then the server is replaceable.
- A new server asks what should run, and starts it.
- Session Manager instead of SSH, a small role instead of keys.

## Check yourself

**1. Why does the server write down the number of its release outside of itself?**

<details>
<summary>Answer</summary>

So that the next server knows what to start. If the number were only on the old server, it would be gone together with it.

</details>

**2. What would happen without `ignore_changes = [ami]`?**

<details>
<summary>Answer</summary>

When Ubuntu publishes a new image, your next `apply` would replace the server, although you only wanted to change something small.

</details>

**3. What is the advantage of a role over an access key in a file?**

<details>
<summary>Answer</summary>

There is nothing to steal or to forget. The rights are lent for a short time and renewed by themselves, and they belong only to this server.

</details>

Next: [Lesson 11.6, The address the world sees](06-the-address-the-world-sees.md)
