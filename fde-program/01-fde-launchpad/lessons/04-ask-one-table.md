# Lesson 1.4: Ask one table

*Reading: 12 minutes. You need: Python 3.11 or newer. No SQL knowledge.*

Priya asks: "How many orders are stuck right now?" You could write an e-mail to the IT department and get an Excel sheet tomorrow. Or you ask the database yourself. It answers in a hundredth of a second, if you speak its language.

That language is **SQL**. It is fifty years old, and it is still the most useful language an FDE can learn. Every customer has a database. Nearly every one understands SQL.

## Start the practice databases

```bash
cd fde-program/01-fde-launchpad/project
python sql-gym/gym.py start
```

```text
Both practice databases are ready. Next:  python gym.py show 1
```

You now have two databases on your computer. `core` is clean and modern. `legacy` looks like Meridian's old system, with all its mistakes. Nothing has to be installed, and you cannot break anything: `start` makes both of them new.

With `sql` you can ask whatever you like:

```bash
python sql-gym/gym.py sql "SELECT sku, name, category FROM products LIMIT 3"
python sql-gym/gym.py tables          # all tables and their columns
```

## A table is a list with rules

A table has columns with names, and rows. Each row is one thing: one customer, one order. The **primary key** is the column that finds exactly one row, here `order_id`. No two rows have the same one.

A question to a table has always the same parts:

```sql
SELECT city, COUNT(*) AS customers     -- which columns do I want to see?
FROM customers                         -- from which table?
WHERE status = 'active'                -- only these rows
GROUP BY city                          -- make one pile for each city
HAVING COUNT(*) > 100                  -- only piles bigger than 100
ORDER BY customers DESC                -- the biggest first
LIMIT 5;                               -- five are enough
```

You do not need all parts every time. `SELECT` and `FROM` are enough. But the order in which you write them never changes.

## The order in which it works

The database does not read your query from top to bottom.

![The order in which a query works](../images/query-order.png)

This picture explains most errors of the first month. Look at the two notes under it again when your query fails.

## Counting and adding up

`GROUP BY` makes piles. After that you see one row for each pile, and you ask something about the pile: `COUNT(*)`, `SUM(...)`, `AVG(...)`, `MIN(...)`, `MAX(...)`.

```bash
python sql-gym/gym.py sql "SELECT status, COUNT(*) AS n FROM orders GROUP BY status ORDER BY n DESC LIMIT 3"
```

```text
status     n
---------  ----
delivered  9963
cancelled  747
returned   565
(3 rows)
```

## Three traps

**1. Nothing is not a value.** An empty field is `NULL`. It means "we do not know". You cannot compare with it, because nobody knows if two unknown things are the same.

```sql
SELECT COUNT(*) FROM customers WHERE email = NULL;     -- always 0, always wrong
SELECT COUNT(*) FROM customers WHERE email IS NULL;    -- correct
```

`COUNT(*)` counts rows. `COUNT(email)` counts only the rows in which there is an e-mail. In the old database that is a difference of 45 customers:

```text
customers  with_email
---------  ----------
2020       1975
```

**2. Whole numbers stay whole.** `7 / 2` is 3 in many databases. Meridian stores money in paise, so write `total_paise / 100.0` with the `.0`.

**3. Without `ORDER BY` there is no order.** The rows come as they please. Today it looks sorted. After the next update it does not.

## Why money is stored in paise

Computers calculate with fractions in base two, and one tenth does not fit into it. In most languages `0.1 + 0.2` is `0.30000000000000004`. One order does not care. Twelve thousand orders do, and Grace from the finance department finds every paisa.

So money is a whole number of the smallest coin. ₹409.90 is stored as `40990`. You divide only when you show it to a person.

## Try it

Level 1 of the SQL gym has ten questions with one table each.

```bash
python sql-gym/gym.py show 1       # read the question
                                   # write your answer into sql-gym/answers/01.sql
python sql-gym/gym.py check 1      # PASS or NOT YET, with the reason
python sql-gym/gym.py hint 1       # a small push
python sql-gym/gym.py progress     # how far am I?
```

Try each one for ten minutes before you look at `hint`, and use `solution` only at the end.

## Remember

- FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT: that is how the database works.
- `NULL` means unknown. Use `IS NULL`.
- Money is a whole number of paise.

## Check yourself

**1. What is the difference between `WHERE` and `HAVING`?**

<details>
<summary>Answer</summary>

`WHERE` throws away single rows before the piles are made. `HAVING` throws away whole piles afterwards. "Orders over 1,000 rupees" is WHERE. "Cities with more than 100 customers" is HAVING.

</details>

**2. A column has 100 rows, 20 of them are NULL. What are `COUNT(*)`, `COUNT(col)` and `AVG(col)` about?**

<details>
<summary>Answer</summary>

`COUNT(*)` is 100, `COUNT(col)` is 80, and `AVG(col)` is the average of the 80 known values. The unknown ones are not counted as zero.

</details>

**3. Why does this fail: `SELECT city, COUNT(*) AS n FROM customers WHERE n > 100 GROUP BY city`?**

<details>
<summary>Answer</summary>

`WHERE` works before the piles exist, and the name `n` is only made in SELECT. Use `HAVING COUNT(*) > 100`.

</details>

Next: [Lesson 1.5, Bring tables together](05-bring-tables-together.md)
