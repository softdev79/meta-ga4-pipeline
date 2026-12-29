# Lesson 11.6: The address the world sees

*Reading: 10 minutes. You need: lessons 11.5 and 9.6 (names, doors, certificates).*

Priya types the address into her phone, in the car between two stores. It takes four seconds, and the browser says "Not secure". "I cannot show this to the board," she writes.

She is right about both. The server stands in Virginia, she stands on a road near Nashik, and nobody has proved to her phone that this is really Meridian.

## What happens between her phone and the server

![The way of a request](../images/edge.png)

1. **The name.** The phone asks the phone book of the internet, **DNS**: where is `ops.meridian.example`?
2. **The proof.** The other side shows a **certificate**: "I am really this one, and somebody whom you trust has checked it." From then on everything is encrypted (**TLS**).
3. **The way.** The question travels to the server and back.

**CloudFront** stands in the middle, with houses in many cities, also in India. The phone talks to the nearest one. The proof takes place there and not in Virginia, and that alone saves several long journeys.

## What may be kept, and what never

CloudFront can keep answers and give them to the next visitor. For a picture that is wonderful. For the order of a customer it is a catastrophe. So there are three rules:

| Address | Keep it? | Why |
|---|---|---|
| `/assets/*` | for a year | The names contain a fingerprint of the content: `app-3f9c.js`. New content gets a new name |
| the pages | as the server says | nginx tells it for each file |
| `/api/*`, `/copilot/*`, `/agent/*` | **never** | The answer belongs to one person |

One wrong line here, and Arjun sees what Priya sees. It has happened to large companies, on Christmas Day, with the addresses of strangers.

For the addresses with passwords we go one step further: `https-only`. A page is forwarded politely from `http` to `https`. A login is refused, because by the time you forward it, the password has already travelled in clear text.

## A name of your own

You do not need one for the labs. CloudFront gives you a free name, `https://d1234.cloudfront.net`, with a valid certificate.

If you want your own (a `.in` domain costs a few hundred rupees per year), put two lines into `terraform.tfvars`, and Terraform does four things:

1. It orders a certificate. It is free.
2. AWS says: "Prove that the name is yours. Write this secret word into your DNS." Terraform writes it.
3. AWS sees the word and signs the certificate.
4. The name points to CloudFront.

The certificate must lie in `us-east-1`, no matter where your server stands, because CloudFront looks only there. This costs everybody one hour, once. Now not you.

It renews itself as long as the secret word stays in the DNS. Expired certificates are one of the most common reasons why big websites are down, and it is always embarrassing.

## The headers

A few lines that CloudFront adds to every answer: only load scripts from us, never show this page inside another page, come back only with `https`. They cost nothing and stop whole classes of attacks. Meera has a tool that checks them.

## The honest gap

Look closely at the picture. From the phone to CloudFront: encrypted. From CloudFront to our server: **not encrypted**. The server has no certificate of its own.

We chose this for the lab, and it stands in the code as a comment. For a client you have three ways: a load balancer with a certificate, a certificate on the server, or a private connection from CloudFront into your network. Each costs money or work. You will put it on the list in Module 13, where Meera asks.

An open gap with a name is much better than a hidden one.

## Try it

```bash
curl -sI https://aws.amazon.com | grep -iE "server|cache|strict"
```

What can you read out of the answer? Try it with your bank.

## What goes wrong

- **"I have changed it, but I still see the old page."** Somebody keeps it: the browser, CloudFront, or the DNS. Find out who, before you search in the code. Files with a fingerprint in the name do not have this problem.
- **DNS needs time.** Each entry has a time for which others may remember it. Before a move, make it short.
- **It takes a few minutes** until CloudFront has told all its houses. Terraform waits for it.

## Remember

- CloudFront brings the proof and the pictures close to the visitor.
- What belongs to one person is never kept for others.
- Name your gaps. Do not wait until somebody finds them.

## Check yourself

**1. Why may `/assets/app-3f9c.js` be kept for a year?**

<details>
<summary>Answer</summary>

The name contains a fingerprint of the content. If the content changes, the name changes, and nobody asks for the old one any more.

</details>

**2. A user sees the data of another user. Where do you look first?**

<details>
<summary>Answer</summary>

At everything that keeps answers: the rules of CloudFront, then your own cache. Is there a rule that keeps answers under `/api`?

</details>

**3. Why does AWS want a secret word in your DNS?**

<details>
<summary>Answer</summary>

Only somebody who controls the name can write it there. Otherwise anybody could get a certificate for the name of your bank.

</details>

Next: [Lesson 11.7, A robot with a letter](07-a-robot-with-a-letter.md)
