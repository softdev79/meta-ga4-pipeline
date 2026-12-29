# Lesson 13.4: Secrets and envelopes

*Reading: 11 minutes. You need: lesson 13.3, Module 11.*

"Is the connection to the database encrypted?" asks Meera.

"Yes," you say. "`sslmode=require`."

"And who is at the other end?"

"The database."

"How do you know?"

## Encrypted, but with whom?

Think of a letter in a thick, sealed envelope. Nobody can read it on the way. But who opens it? If you handed it to a stranger who said "I am the bank", the thick envelope did not help at all.

`require` is the envelope. It does not look at the face. So we built an impostor: a small program that says "I am the database, of course we are encrypted, and now your password, please". And we visited both, in both ways:

```text
sslmode=require
   the real database   connected
   the impostor        the impostor has our password: "only-for-the-lab"
sslmode=verify-full
   the real database   connected
   the impostor        refused, nothing was said: certificate verify failed
```

![An envelope without looking at the face](../images/passport.png)

`verify-full` looks at the passport, the **certificate**. Three things must be right: it has been signed by an office that we trust, it is not too old, and the name in it is the name we wanted to visit. For RDS the office belongs to Amazon, and its public part is a [file to download](https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem). You put it into your image and point to it with `sslrootcert`.

In your browser this happens all day without you. Between two programs, somebody has to switch it on. And when a check fails, please do not "repair" it like this:

```python
requests.get(url, verify=False)      # now anybody is the bank
```

Search the client's code for `verify=False`. You will find one.

## The open stretch in our own system

In lessons 4.9 and 11.6 we promised to be honest here. Between CloudFront and our server the data travels without encryption, because our server has no certificate. Now it goes on the list. The ways to close it:

| Way | Work | Price |
|---|---|---|
| A load balancer with a certificate in front of the server | small, needs a domain of your own | about 17 USD a month |
| A certificate on the server itself | medium: it has to be renewed by a program | 0, needs a domain |
| CloudFront reaches the server privately (VPC origin) | medium: the server loses its public address, but then needs another way out | 0 for the way in |

The third one does not encrypt more by itself, but the stretch no longer runs over the public network. For real customers: the first one. For your lab: write it down as accepted, with the reason "no real data" and an end date. This is exactly what an accepted risk looks like.

A second small gap at the same place: our firewall lets in only CloudFront. But *anybody* can make a CloudFront distribution and point it at our server. The remedy is a secret header that only our distribution adds, and that the server checks.

## Where secrets live

There are three good places and many bad ones.

- **Good:** the parameter store or Secrets Manager, a secret in Kubernetes that comes from there, a password manager for people.
- **Bad:** the code, a chat, an e-mail, a photo of the whiteboard, "only for now".

The worst one is **Git**. A commit is for ever. You delete the line, make a new commit, and the old one still has it. If the repository was public even for a minute, the secret is gone. In our drill, it takes the thief *nine minutes*. Programs read every push to GitHub, all day long.

So if it happens to you, the order is:

1. **Make the secret worthless.** Switch it off, make a new one. Now, before you finish reading this sentence.
2. Look what was done with it in the meantime.
3. Then, if you like, tidy up the history. It is only cosmetics.

People do it the other way round, because the history is embarrassing. Every minute with a valid key is a gift.

And better than any order: the secret never gets in. `scan.sh hook` puts a small guard in front of your commits. It refuses if something looks like a key.

## Change them, without fear

Harish admits: "We have not changed that password for six years. We do not know what would break." That is the real problem, and not the age of the password.

So practise it. In a good system a secret can be changed on an ordinary Tuesday: two keys are valid at the same time, the programs move over to the new one, the old one is switched off, you wait a day, then you delete it. If you can do that calmly, the 3 a.m. version is easy.

## On the disk

Encryption on the disk ("at rest") costs one click and nearly nothing. It helps against a stolen disk and a snapshot shared with the wrong account. It does *not* help against somebody who comes in through the program: for them the database opens its envelopes itself. Switch it on, and do not think that you are finished.

## Try it

In your Module 11, find the line with `sslmode`. What would you have to add to the image and to the address? (Lab 13.4 does it with a real PostgreSQL.)

## What goes wrong

- **`verify=False` "because of the company proxy".** Install the certificate of the proxy instead.
- **The certificate that expires.** Lesson 12.9 was about one of these. Who gets the warning, and do they read it?
- **The secret in the log.** `print(settings)` is enough. Look into your own logs for it.

## Remember

- Encrypted is not enough. You must know with whom.
- A secret in Git is not a secret any more. First make it worthless.
- If you cannot change a secret on a Tuesday, you have a problem.

## Check yourself

**1. The impostor's certificate has the right name in it. Why is it refused?**

<details>
<summary>Answer</summary>

No office that we trust has signed it. Anybody can print a passport with any name. The signature is what counts.

</details>

**2. You have pushed a key and deleted it 30 seconds later. Are you safe?**

<details>
<summary>Answer</summary>

No. It is in the history, and perhaps already read. Switch the key off, then look into CloudTrail to see if somebody used it.

</details>

**3. The database is encrypted on disk. Somebody uses SQL injection in the portal. Does the encryption help?**

<details>
<summary>Answer</summary>

No. The database decrypts for each question that comes in over the normal way. Against this, only the repair of the program helps, and small rights of the database user.

</details>

Next: [Lesson 13.5, What others have written](05-what-others-have-written.md)
