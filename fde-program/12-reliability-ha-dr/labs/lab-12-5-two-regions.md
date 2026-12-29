# Lab 12.5: Two regions

| | |
|---|---|
| **Time** | 2 hours, the first half without an account |
| **Cost** | less than 0.01 USD |
| **AWS services** | Lambda and DynamoDB in two regions, optional CloudFront |
| **You need** | Python, for the second half Terraform and `aws login` (lab 11.3). Lesson 12.6 |
| **You learn** | To lose a whole region without losing a customer |

> [!NOTE]
> The first half runs on your computer. The second half was tested with a pretend AWS and with `terraform validate`, not with a real account. Your times will be different, and they are the interesting ones.

## Step 1: Two pretend regions

```bash
cd fde-program/12-reliability-ha-dr/project/two-regions
python drill.py --local
```

```text
An order made in us-east-1 can be seen in us-west-2 after 1.0 seconds.

  0.0 s   10 orders per second. The app of our customers knows both addresses
 10.0 s   us-east-1 is switched off
 20.0 s   us-east-1 is repaired
 30.0 s   the last answer is there

300 orders, 300 accepted, 0 customers saw an error.
198 were taken by us-east-1, 102 by us-west-2. 2 had to be sent more than once.
An order took 41 ms, one that had to move 171 ms, the slowest 190 ms.

us-east-1 knows 300 of the new orders, us-west-2 300. The same ones, every order exactly once.
```

Where is the cleverness that saved the customers? Not in the regions. Open `drill.py`, class `App`, function `order`. It has about ten lines.

## Step 2: The trap with the numbers

```bash
python drill.py --local --own-numbers
```

```text
us-east-1 knows 301 of the new orders, us-west-2 301. Not the same! Missing: 0 and 0, too many: 1
```

300 customers, 301 orders. Somebody gets two parcels. Find the place in `handler.py` where the number is made, and explain in two sentences what happens in both cases.

## Step 3: The trap with the last pieces

```bash
python drill.py --local --last-pieces
```

```text
One shelf for both regions. Each one looks at its own copy:
  us-east-1 sold 10, us-west-2 sold 10. Together 20, and we had 10.   10 customers paid for nothing.

Each region has its own shelf with five pieces:
  us-east-1 sold 5, us-west-2 sold 5. Together 10, and we had 10.
```

But the second way has a price, too. What does a customer in us-east-1 see when its five pieces are sold, and there are still three on the other shelf? What would you suggest to Arjun?

## Step 4: For real

Look into `main.tf` first. One line builds everything twice: which one?

```bash
aws login --region us-east-1
terraform init
terraform plan
terraform apply
python drill.py
```

The addresses are not open to the internet. The program signs each request with your rights.

Write down: how long do news need between the real regions? How long did a moved order take? Compare with the pretend ones.

## Step 5: Break it by hand

```bash
python drill.py break us-east-1
aws lambda get-function-configuration --function-name meridian-two-regions --region us-east-1 --query Environment
python drill.py repair us-east-1
```

And in the console: open the table `meridian-two-regions` in **both** regions (top right), and look for the same order.

## Step 6, optional: A page that moves by itself

```bash
terraform apply -var page=true        # about five minutes
terraform output page
```

Put an order number into the address and open it. Then `break us-east-1`, and open it again. CloudFront goes to the second region by itself. For looking. Why not for ordering?

## You are finished when

- [ ] You can point at the ten lines that saved the customers
- [ ] You can explain both traps without looking
- [ ] You know the real time between two regions, or the reason why you stayed with the pretend ones

## If something does not work

| What you see | What to do |
|---|---|
| `I find no regions` | `terraform apply` was not finished, or you are in another folder |
| `need to pip install "botocore[crt]"` | `pip install -r ../requirements.txt` |
| 403 for every request | Your login has ended: `aws login` again |
| `terraform destroy` complains that the table was a source in the last 24 hours | DynamoDB protects a table from which a copy was just made. Run `destroy` again the next day. A nearly empty table costs nothing until then |

## Clean up

```bash
terraform destroy
python ../../../tools/aws/leftovers.py --region us-east-1
python ../../../tools/aws/leftovers.py --region us-west-2
```

**Both regions.** Forgotten things in a region that nobody looks at are the most expensive ones.

Next: [Lab 12.6, Beside, never over](lab-12-6-beside-never-over.md)
