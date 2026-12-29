# Lab 13.4: Show me your passport

| | |
|---|---|
| **Time** | 90 minutes |
| **Cost** | 0 |
| **AWS services** | none. Step 4 prepares a change for the stack of Module 11 |
| **You need** | Docker, Python, `openssl`, lesson 13.4 |
| **You learn** | Why "encrypted" is only half of the answer |

## Step 1: Two databases, one honest

```bash
cd fde-program/13-security-incident-response/project/tls-lab
pip install "psycopg[binary]"
python tls.py
```

```text
sslmode=require
   the real database   connected
   the impostor        the impostor has our password: "only-for-the-lab"
sslmode=verify-full
   the real database   connected
   the impostor        refused, nothing was said: certificate verify failed
```

Both conversations with the impostor were encrypted, or were about to be. In one of them we gave our password to a stranger.

## Step 2: Look at the passports

```bash
openssl x509 -in build/real.crt  -noout -subject -issuer -enddate
openssl x509 -in build/false.crt -noout -subject -issuer -enddate
```

The subject is the same. Look at `issuer`. Who has signed the false one? Himself. Anybody can do that.

And a real one, from the internet:

```bash
openssl s_client -connect github.com:443 -servername github.com </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -enddate
```

## Step 3: Read the impostor

Open `tls.py` and read the function `impostor`. It has about twenty lines. What does it need to know about PostgreSQL to steal a password? Very little.

Now one experiment. In the function `visit`, change `host=NAME` to `host="other.meridian.internal"` and run it again. What does `verify-full` say to the *real* database now? Then try `sslmode="verify-ca"`. What does that one *not* check? Change it back.

<details>
<summary>What you should see</summary>

`verify-full` refuses the real one, too, because the name in the passport is another one. `verify-ca` lets it in: signed by our office, never mind the name. With Amazon's office that is not enough: it signs the passports of *all* RDS databases, also the one of a thief with an AWS account.

</details>

## Step 4: Meridian, for real

Find the line in Module 11:

```bash
grep -rn sslmode ../../../11-aws-terraform/project/k8s/
```

Plan the change, in this order. Each step alone breaks nothing:

1. The backend image gets the file of Amazon's passport office: in the Dockerfile, `ADD --checksum=sha256:... https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem /etc/ssl/rds.pem`. (Why the checksum? Lesson 13.5.)
2. Release. Nothing changes yet.
3. The address gets `?sslmode=verify-full&sslrootcert=/etc/ssl/rds.pem`. Release.
4. Proof: with a wrong file, the program must *refuse* to connect. A check that never says no is no check.

If you still do sprints with Module 11, do it there. Otherwise write it as a pull request with the [review sheet of Module 11](../../11-aws-terraform/templates/infrastructure-review.md).

> [!NOTE]
> Steps 1 to 3 are tested with the containers of this lab. The change for RDS in step 4 is written from the documentation. We have not tried it in a real account.

## Step 5: The other open stretch

Between CloudFront and the server nothing is encrypted. Choose one of the three ways of lesson 13.4 for a real Meridian, and one for your lab. Write both as two lines for the readiness review: decision, reason, price, owner, end date.

## You are finished when

- [ ] You can explain the difference between `require`, `verify-ca` and `verify-full`
- [ ] You have a plan in four steps in which nothing breaks
- [ ] The open stretch stands on your list of accepted risks

## If something does not work

| What you see | What to do |
|---|---|
| `Unknown option: -CA` or no signature | Your `openssl` is older than 3.0 (`openssl version`). On a Mac: `brew install openssl` |
| `port is already allocated` | Something uses 5451. Change `REAL` in `tls.py` |

## Clean up

```bash
python tls.py down
```

Next: [Lab 13.5, The ingredients](lab-13-5-the-ingredients.md)
