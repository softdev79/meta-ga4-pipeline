# Lesson 1.5: Bring tables together

*Reading: 13 minutes. You need: lesson 1.4 and questions 1 to 10 of the gym.*

A colleague before you made a report: *Orders with toys brought us 33.5 million rupees.* The board was happy and bought more toys. Then Grace added up the same orders by hand and got 28.1 million.

Nobody had typed a wrong number. One word in a query had counted 5.4 million rupees twice. The word was `JOIN`. In this lesson you learn to use it, and to notice when it lies.

## One thing in one place

Why are there six tables and not one big Excel sheet?

![Meridian's clean core: six tables](../images/core-schema.png)

Because every fact should stand in exactly one place. If Asha moves to another city, you change one row. If her city stood in each of her orders, you would change forty rows and forget two.

The arrows are **foreign keys**. `orders.customer_id` points at a row in `customers`. The database checks it: an order for a customer who does not exist is refused.

Look at `order_items`. It has its own `unit_price_paise`, although the product has a price too. That is not a mistake. The price in `products` is the price of today. The price in `order_items` is what this customer paid on that day. If you delete it, next month's price increase changes last month's bills.

You find the full schema in [core-schema/schema.sql](../project/core-schema/schema.sql). Read the comments, each rule has a reason.

## JOIN puts the pieces together again

```sql
SELECT o.order_id, c.full_name, o.total_paise / 100.0 AS rupees
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.status = 'picking'
ORDER BY o.ordered_at
LIMIT 5;
```

Read it like this: take each order, look for the customer with the same number, and put the two rows next to each other. `o` and `c` are short names. With two or more tables, always write them in front of the column, then the next reader knows where it comes from.

## Who finds no partner?

![JOIN and LEFT JOIN](../images/joins.png)

`JOIN` keeps only pairs. `LEFT JOIN` keeps every row of the left table, and fills the missing side with NULL.

That gives you one of the most useful tricks in SQL: *find what is missing*. Customers who never ordered. Products that nobody bought. And in an old database: orders whose customer does not exist.

```bash
python sql-gym/gym.py sql --legacy "SELECT COUNT(*) AS orphans FROM ORD_HDR o LEFT JOIN CUST_MST c ON c.CUST_ID = o.CUST_ID WHERE c.CUST_ID IS NULL"
```

```text
orphans
-------
53
```

53 orders belong to nobody. With a normal `JOIN` they would have disappeared from your report without a word.

## The fan-out trap

Here is how 5.4 million rupees were counted twice.

![The fan-out trap](../images/fan-out.png)

When one order has three lines, `JOIN order_items` makes three rows out of it. The total of the order now stands in each of them. `SUM(o.total_paise)` adds it three times.

```sql
-- wrong: an order with three toys counts three times
SELECT SUM(o.total_paise) / 100.0
FROM orders o
JOIN order_items i ON i.order_id = o.order_id
JOIN products p ON p.product_id = i.product_id
WHERE p.category = 'Toys';

-- right: first find the orders, then add up each one once
SELECT SUM(total_paise) / 100.0
FROM orders
WHERE order_id IN (SELECT i.order_id
                   FROM order_items i
                   JOIN products p ON p.product_id = i.product_id
                   WHERE p.category = 'Toys');
```

| | Orders | Rupees |
|---|---|---|
| Wrong | 4,573 | 33,454,791 |
| Right | 3,951 | 28,083,099 |

Do not repair it with `DISTINCT`. `SUM(DISTINCT total_paise)` looks clever, but two different orders with the same total would be counted once. Now you are wrong in the other direction.

**The habit that saves you:** before you trust a query with a JOIN, count. `SELECT COUNT(*)` before the join, and again after it. If the number grows and you did not expect it, stop.

## Remember

- Every fact in one place. The price of the day of the sale is its own fact.
- `JOIN` drops rows without a partner, in silence. `LEFT JOIN ... IS NULL` finds them.
- A join to "many" multiplies the rows of "one". Count before and after.

## Check yourself

**1. You join 12,000 orders with their 25,900 lines. How many rows do you get?**

<details>
<summary>Answer</summary>

About 25,900: one for each line that has an order. Everything that belongs to the order (its total, its customer) is now there about twice.

</details>

**2. Your report shows 11,947 orders, but the table has 12,000. What is the most likely reason?**

<details>
<summary>Answer</summary>

A `JOIN` found no partner for 53 orders and dropped them. Find them with `LEFT JOIN ... WHERE ... IS NULL`, and then talk about them with the owner of the data.

</details>

**3. Why is the price stored in `order_items` as well as in `products`?**

<details>
<summary>Answer</summary>

They are two different facts: the price today, and the price that this customer paid on that day.

</details>

**Now do questions 11 to 22 of the gym.** Number 22 is the fan-out trap.

Next: [Lesson 1.6, Questions that sound hard](06-windows-and-indexes.md)
