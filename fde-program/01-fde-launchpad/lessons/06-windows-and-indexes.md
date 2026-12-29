# Lesson 1.6: Questions that sound hard

*Reading: 13 minutes. You need: lesson 1.5.*

"Show me the best product in each category." It sounds like a small question. You try `GROUP BY category` and `MAX(price)`, and you get the highest price. But which product was it? The names are gone. You folded the rows, and now they are flat.

These questions come every week: the best in each group, the newest for each customer, the running total, today compared with yesterday. For all of them there is one tool: the **window function**.

## Fold or look over the fence

![GROUP BY folds, a window looks over the fence](../images/window.png)

`GROUP BY` makes one row out of many. A window function keeps every row and lets it look at its neighbours. You recognise it by the word `OVER`.

```sql
SELECT category, name, unit_price_paise / 100.0 AS rupees,
       RANK() OVER (PARTITION BY category ORDER BY unit_price_paise DESC) AS place
FROM products;
```

- `PARTITION BY category`: look only at rows of the same category
- `ORDER BY ... DESC`: in this order
- `RANK()`: tell me my place

```text
category  name                  rupees    place
--------  --------------------  --------  -----
Kitchen   Steel Bottle Plus     4,881.99  1
Kitchen   Knife Set Max         4,845.00  2
Kitchen   Knife Set Pro         4,805.99  3
```

## Give a step a name: WITH

You want only place 1. But `WHERE place = 1` does not work, because the window is calculated after WHERE. So you build the question in two steps, and give the first one a name.

```sql
WITH ranked AS (
    SELECT category, name, unit_price_paise / 100.0 AS rupees,
           ROW_NUMBER() OVER (PARTITION BY category ORDER BY unit_price_paise DESC) AS place
    FROM products
)
SELECT category, name, rupees
FROM ranked
WHERE place = 1;
```

```text
category     name               rupees
-----------  -----------------  --------
Apparel      Denim Jacket Mini  3,952.00
Electronics  Headphones Pro     7,871.99
Home         Floor Mat Classic  3,488.00
Kitchen      Steel Bottle Plus  4,881.99
Toys         Puzzle Box Max     2,479.99
```

`WITH ranked AS (...)` is called a *common table expression*. Think of it as a named step in a recipe. Long queries become readable when each step has a good name.

`ROW_NUMBER` or `RANK`? When two products cost the same, `RANK` gives both place 1, and `ROW_NUMBER` picks one of them. For "exactly one per group" take `ROW_NUMBER`, and add a second column to `ORDER BY` so that the choice is always the same one.

## The same trick cleans old data

In the old database 20 customers are there twice. The newer row has the higher `ROW_VER`. Which one do you keep?

```sql
WITH ranked AS (
    SELECT CUST_ID, CUST_NM, ROW_VER,
           ROW_NUMBER() OVER (PARTITION BY CUST_ID ORDER BY ROW_VER DESC) AS rn
    FROM CUST_MST
)
SELECT CUST_ID, CUST_NM, ROW_VER, rn FROM ranked WHERE CUST_ID IN (7, 8, 106);
```

```text
CUST_ID  CUST_NM        ROW_VER  rn
-------  -------------  -------  --
7        Tara Kumar     1008     1
7        Tara Kumar     1007     2
8        BHAVNA CHOPRA  1009     1
106      NIKHIL YADAV   1108     1
106      NIKHIL YADAV   1107     2
```

Keep `rn = 1`. This is the most used window query in all data work. You will write it in Module 2 again.

## Running totals and yesterday

```sql
WITH daily AS (SELECT date(ordered_at) AS day, COUNT(*) AS orders FROM orders GROUP BY day)
SELECT day, orders,
       SUM(orders) OVER (ORDER BY day)          AS running,
       orders - LAG(orders) OVER (ORDER BY day) AS change
FROM daily ORDER BY day LIMIT 4;
```

```text
day         orders  running  change
----------  ------  -------  ------
2026-08-22  10      10       NULL
2026-08-23  126     136      116
2026-08-24  156     292      30
2026-08-25  121     413      -35
```

`LAG` looks one row back, `LEAD` one row ahead. The first day has no yesterday, so it is NULL and not 0.

## Why is my query slow?

With 12,000 orders nothing is slow. With 12 million, the same query can take a minute. Ask the database how it will work:

```bash
python sql-gym/gym.py sql "EXPLAIN QUERY PLAN SELECT * FROM orders WHERE customer_id = 42"
python sql-gym/gym.py sql "EXPLAIN QUERY PLAN SELECT * FROM orders WHERE total_paise = 756600"
```

```text
SEARCH orders USING INDEX ix_orders_customer (customer_id=?)
SCAN orders
```

`SCAN` reads the whole table, row by row. `SEARCH ... USING INDEX` opens the book at the right page. An **index** is like the index at the end of a book: a sorted list with the page numbers.

An index is not free. Each one must be updated on every write, and it needs space. So we make an index only for a question that is really asked. In our schema each index has its question next to it:

```sql
CREATE INDEX ix_orders_customer ON orders (customer_id, ordered_at);   -- "show this customer's orders"
CREATE INDEX ix_orders_status   ON orders (status, ordered_at);        -- "what is stuck in picking?"
```

The order of the columns matters. A telephone book is sorted by family name, then by first name. It helps you to find all Khans. It does not help you to find everybody who is called Sofia. The same is true for `(customer_id, ordered_at)`: good for one customer, useless for "all orders of yesterday".

In PostgreSQL the command is `EXPLAIN`, and `EXPLAIN ANALYZE` runs the query and shows the real times. You will use it in Module 7.

## Remember

- `GROUP BY` folds rows, `OVER (...)` keeps them.
- Best in each group, or newest of each customer: `ROW_NUMBER()` in a `WITH`, then `WHERE rn = 1`.
- `EXPLAIN` before you guess. An index is made for a question, and the first column counts.

## Check yourself

**1. You need the last three orders of every customer. What is the plan?**

<details>
<summary>Answer</summary>

`ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY ordered_at DESC, order_id DESC)` in a `WITH`, then `WHERE rn <= 3`.

</details>

**2. There is an index on `(status, ordered_at)`. Does it help for `WHERE ordered_at > '2026-11-01'`?**

<details>
<summary>Answer</summary>

Hardly. The list is sorted by status first. It is like looking for a first name in a telephone book. It helps for `WHERE status = 'picking' AND ordered_at > ...`.

</details>

**3. Why not simply create an index on every column?**

<details>
<summary>Answer</summary>

Every write must update all of them. Writing gets slower and the database needs more space. Make one when a real question is slow.

</details>

**Now do questions 23 to 32 of the gym.**

Next: [Lesson 1.7, Read a database that nobody explains](07-read-an-old-database.md)
