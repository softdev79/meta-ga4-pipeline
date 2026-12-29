# Lesson 11.3: A piece of land

*Reading: 10 minutes. You need: lessons 9.5 and 9.6 (networks).*

"Is the database on the internet?" asks Meera Nair on the phone. She has asked this question eleven times this year, at eleven suppliers. Six said "of course not" and were wrong.

You want to answer with a drawing and a test, not with a promise.

## The network of Module 9, for real

In Module 9 you had seven computers in a container, with streets, routers and doors. On AWS, the same things have other names:

| Module 9 | AWS |
|---|---|
| Our own network | **VPC** |
| A street | **Subnet**, always in one zone |
| The sign at the crossroads | **Route table** |
| The gate to the city | **Internet gateway** |
| The door of a house | **Security group** |

![Our network](../images/network.png)

And now the sentence that saves you many arguments. **A subnet is public or private because of its route table, and because of nothing else.** There is no switch called "public". If the table has a line `0.0.0.0/0 → internet gateway`, it is public. Without it, it is private.

## Two zones, four streets

A **zone** is one or more buildings with their own power. A region has several. One can fail, and it happens.

So we take two zones, and in each one a public and a private street:

```hcl
resource "aws_subnet" "private" {
  for_each          = local.zones
  availability_zone = each.key
  cidr_block        = cidrsubnet(var.cidr, 8, 11 + each.value) # 10.70.11.0/24 and 10.70.12.0/24
}
```

`cidrsubnet` does the calculation from lesson 9.5 for you.

Which addresses do you choose? The ones the client does **not** use. Harish has `192.168.10.0/24` in the office. If your cloud has the same, you can never connect the two. Ask on day one. Afterwards you cannot change it without building new.

## The most expensive arrow

Servers in private streets often need a way *out*, for updates and images. The normal answer is a **NAT gateway**: out yes, in no. It costs 0.045 USD per hour, plus the data. That is **33 USD per month**, and for two zones you want two.

Our network has none. This saves more than everything else together, and it is not a trick:

- In the private streets live only the database and the cache. They never need the internet.
- The server needs it, so it stands in the public street. "Public" is only the street. **The door is closed anyway:** its security group lets in nobody except CloudFront.
- For S3 there is a private way that costs nothing (a *gateway endpoint*).

For a client with twenty servers you would decide differently: servers in the private streets, a load balancer in the public ones, one NAT gateway per zone. This is a decision with a price. Write it down (you know the template from Module 7).

## Doors that know names

In Module 9 a rule said "from 10.0.2.10". On AWS a door can point at another door:

```hcl
resource "aws_vpc_security_group_ingress_rule" "postgres" {
  for_each                     = var.allowed          # { server = the security group of our server }
  referenced_security_group_id = each.value
  from_port                    = 5432
  to_port                      = 5432
}
```

"Who carries the badge *server* may come to the database." The server gets a new address tomorrow? The rule is still right.

And the door of the server points at a list that AWS looks after: all addresses from which CloudFront visits servers. Nobody can go around the front entrance.

## Prove it

Terraform can test itself, without an account, in one second, with a pretend AWS:

```hcl
run "private_means_no_way_to_the_internet" {
  assert {
    condition     = aws_route.to_the_internet.route_table_id == aws_route_table.public.id && …
    error_message = "The private subnets use a route table that leads to the internet."
  }
}
```

Now Meera's question has an answer that is checked at every change. That is worth more than a drawing, and the drawing is good, too.

## Try it

Your client has the streets 10.0.0.0/16 (office) and 10.70.0.0/16 (another supplier). Which range do you take? (Any private one that does not overlap, for example 10.71.0.0/16. Write it into the network plan from Module 9.)

## What goes wrong

- **A subnet without a zone.** AWS chooses one for you. In us-east-1 there is an old zone without modern servers, and one day your server does not start. We name our zones and leave this one out.
- **The default security group.** Each network has one in which everything may talk to everything. We empty it.
- **"0.0.0.0/0, only for testing."** Bots find an open database within minutes. There is always a better way in, for example Session Manager.

## Remember

- The route table decides whether a street is public.
- Two zones, because one can fail. Addresses that the client does not use.
- Doors point at badges, not at addresses.

## Check yourself

**1. How do you find out whether a subnet is private?**

<details>
<summary>Answer</summary>

Look at its route table. Is there a way for `0.0.0.0/0` to an internet gateway? Then it is public, no matter what it is called.

</details>

**2. Our server stands in a public subnet. Is that a mistake?**

<details>
<summary>Answer</summary>

It is a decision. It needs a way out, and this saves a NAT gateway for 33 USD per month. Nobody gets in, because the security group allows only CloudFront. With many servers you would choose private subnets.

</details>

**3. Why is it better to allow a security group than an address?**

<details>
<summary>Answer</summary>

Addresses change when servers are replaced. The badge stays. And everybody can read the rule: "server may go to database".

</details>

Next: [Lesson 11.4, Things we must not lose](04-things-we-must-not-lose.md)
