"""The 40 SQL gym questions. Try each one yourself before you read a solution."""

CORE, LEGACY = "core", "legacy"
QUESTIONS: list[dict] = []


def q(title, prompt, hint, solution, *, db=CORE, ordered=False):
    QUESTIONS.append({"id": len(QUESTIONS) + 1, "title": title, "prompt": prompt, "hint": hint,
                      "solution": solution.strip(), "db": db, "ordered": ordered})


# ---- Level 1: reading one table (1-10) -------------------------------------------------------------
q("Look at the products", "Show the sku and name of every product in the 'Toys' category.",
  "SELECT the two columns, then filter with WHERE.",
  "SELECT sku, name FROM products WHERE category = 'Toys'")
q("Ten most expensive", "Show sku, name and unit_price_paise of the 10 most expensive products, dearest first. "
  "Break ties by sku (A to Z).", "ORDER BY can take two columns. LIMIT cuts the list.",
  "SELECT sku, name, unit_price_paise FROM products ORDER BY unit_price_paise DESC, sku LIMIT 10", ordered=True)
q("Paise to rupees", "Show sku and the price in rupees (paise divided by 100) for all products under 300 rupees.",
  "Divide by 100.0, not 100. In SQL, integer divided by integer throws the decimals away.",
  "SELECT sku, unit_price_paise / 100.0 FROM products WHERE unit_price_paise < 30000")
q("Which cities?", "List every city our customers live in, once each.", "One keyword after SELECT removes repeats.",
  "SELECT DISTINCT city FROM customers")
q("Find the Khans", "Show customer_id and full_name of customers whose full name ends in 'Khan'.",
  "LIKE uses % to mean 'anything'.", "SELECT customer_id, full_name FROM customers WHERE full_name LIKE '%Khan'")
q("Count the stuck orders", "How many orders are in status 'picking' or 'packed' right now?",
  "COUNT(*) with an IN list.", "SELECT COUNT(*) FROM orders WHERE status IN ('picking', 'packed')")
q("One day of orders", "How many orders were placed on 10 November 2026?",
  "Use >= the start of the day and < the start of the next day. That works even when times have seconds.",
  "SELECT COUNT(*) FROM orders WHERE ordered_at >= '2026-11-10' AND ordered_at < '2026-11-11'")
q("Out of stock", "Show warehouse_id and product_id for every item with nothing left to sell "
  "(on_hand minus reserved is 0).", "You can do arithmetic inside WHERE.",
  "SELECT warehouse_id, product_id FROM inventory WHERE on_hand - reserved = 0")
q("Label the price", "For each product show sku and a label: 'budget' under 500 rupees, 'mid' from 500 to under 2000, "
  "otherwise 'premium'.", "CASE WHEN ... THEN ... ELSE ... END. The first match wins.",
  """SELECT sku, CASE WHEN unit_price_paise < 50000 THEN 'budget'
                      WHEN unit_price_paise < 200000 THEN 'mid' ELSE 'premium' END
FROM products""")
q("Biggest single order", "Show order_id and total_paise of the single largest order that was not cancelled.",
  "Filter, sort, take one.",
  "SELECT order_id, total_paise FROM orders WHERE status <> 'cancelled' ORDER BY total_paise DESC, order_id LIMIT 1")

# ---- Level 2: grouping and joining (11-22) ---------------------------------------------------------
q("Orders per status", "Show each order status and how many orders have it.", "GROUP BY the status.",
  "SELECT status, COUNT(*) FROM orders GROUP BY status")
q("Average basket by payment", "For each payment_method show the average order value in rupees, rounded to 2 decimals. "
  "Leave out cancelled orders.", "ROUND(AVG(...) / 100.0, 2). WHERE runs before GROUP BY.",
  """SELECT payment_method, ROUND(AVG(total_paise) / 100.0, 2) FROM orders
WHERE status <> 'cancelled' GROUP BY payment_method""")
q("Busy customers", "Show customer_id and order count for customers with 40 or more orders.",
  "HAVING filters groups, WHERE filters rows.",
  "SELECT customer_id, COUNT(*) FROM orders GROUP BY customer_id HAVING COUNT(*) >= 40")
q("Who placed it?", "For orders 100001 to 100020 show order_id, the customer's full_name and the order status.",
  "JOIN customers ON the matching customer_id.",
  """SELECT o.order_id, c.full_name, o.status FROM orders o
JOIN customers c ON c.customer_id = o.customer_id WHERE o.order_id BETWEEN 100001 AND 100020""")
q("What was in the box?", "For order 100050 show sku, product name and quantity for each line.",
  "Join order_items to products.",
  """SELECT p.sku, p.name, i.quantity FROM order_items i
JOIN products p ON p.product_id = i.product_id WHERE i.order_id = 100050""")
q("Revenue by category", "Show each product category and its revenue in rupees from delivered orders only. A line's "
  "revenue is unit_price_paise * quantity * (100 - discount_pct) / 100. Round to the nearest rupee.",
  "Three tables: orders, order_items, products. SUM the line revenue. Use 100.0 to keep decimals.",
  """SELECT p.category, ROUND(SUM(i.unit_price_paise * i.quantity * (100 - i.discount_pct) / 100.0) / 100.0)
FROM orders o JOIN order_items i ON i.order_id = o.order_id JOIN products p ON p.product_id = i.product_id
WHERE o.status = 'delivered' GROUP BY p.category""")
q("Customers who never ordered", "How many customers have never placed an order?",
  "LEFT JOIN keeps customers with no match. Then look for NULL on the right side.",
  """SELECT COUNT(*) FROM customers c LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL""")
q("Slowest warehouse", "For each warehouse code show how many orders are in 'paid', 'picking' or 'packed' "
  "(paid for, not yet shipped). Most first.", "Join orders to warehouses, filter, group, order.",
  """SELECT w.code, COUNT(*) AS waiting FROM orders o JOIN warehouses w ON w.warehouse_id = o.warehouse_id
WHERE o.status IN ('paid', 'picking', 'packed') GROUP BY w.code ORDER BY waiting DESC, w.code""", ordered=True)
q("Cancellation rate", "For each payment_method show the percentage of its orders that were cancelled, "
  "rounded to 1 decimal.", "AVG of a CASE that gives 1.0 or 0.0 is a rate.",
  """SELECT payment_method, ROUND(100.0 * AVG(CASE WHEN status = 'cancelled' THEN 1.0 ELSE 0.0 END), 1)
FROM orders GROUP BY payment_method""")
q("Stock value", "Show each warehouse code and the total value of its stock in whole rupees (on_hand times today's "
  "price).", "inventory joins to both warehouses and products.",
  """SELECT w.code, ROUND(SUM(s.on_hand * p.unit_price_paise) / 100.0) FROM inventory s
JOIN products p ON p.product_id = s.product_id JOIN warehouses w ON w.warehouse_id = s.warehouse_id GROUP BY w.code""")
q("Gone quiet", "Show the sku of every product that appears in no order placed on or after 18 November 2026.",
  "NOT EXISTS with a small query that joins order_items to orders.",
  """SELECT sku FROM products p WHERE NOT EXISTS (
  SELECT 1 FROM order_items i JOIN orders o ON o.order_id = i.order_id
  WHERE i.product_id = p.product_id AND o.ordered_at >= '2026-11-18')""")
q("The fan-out trap", "Show total revenue in rupees (2 decimals) of orders that contain at least one 'Toys' item. "
  "Count each order's total_paise once.", "If you join orders to items, an order with 3 toys is counted 3 times. "
  "Find the order ids first, then sum.",
  """SELECT ROUND(SUM(total_paise) / 100.0, 2) FROM orders WHERE order_id IN (
  SELECT i.order_id FROM order_items i JOIN products p ON p.product_id = i.product_id WHERE p.category = 'Toys')""")

# ---- Level 3: CTEs and window functions (23-32) ----------------------------------------------------
q("Orders per day, tidy", "Using a CTE, show the average number of orders per day (2 decimals) for November 2026.",
  "WITH daily AS (...) then AVG over it. DATE(ordered_at) gives the day.",
  """WITH daily AS (SELECT DATE(ordered_at) AS day, COUNT(*) AS n FROM orders
               WHERE ordered_at >= '2026-11-01' GROUP BY DATE(ordered_at))
SELECT ROUND(AVG(n), 2) FROM daily""")
q("Running total", "For 1 to 7 November 2026 show day, orders that day, and the running total of orders so far. "
  "In day order.", "SUM(n) OVER (ORDER BY day) adds up as it goes.",
  """WITH daily AS (SELECT DATE(ordered_at) AS day, COUNT(*) AS n FROM orders
               WHERE ordered_at >= '2026-11-01' AND ordered_at < '2026-11-08' GROUP BY DATE(ordered_at))
SELECT day, n, SUM(n) OVER (ORDER BY day) FROM daily ORDER BY day""", ordered=True)
q("Best seller in each category", "For each category show the sku that sold the most units (all statuses). "
  "Break ties by sku.", "ROW_NUMBER() OVER (PARTITION BY category ORDER BY units DESC, sku), then keep number 1.",
  """WITH sold AS (SELECT p.category, p.sku, SUM(i.quantity) AS units FROM order_items i
              JOIN products p ON p.product_id = i.product_id GROUP BY p.category, p.sku),
ranked AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY category ORDER BY units DESC, sku) AS rn FROM sold)
SELECT category, sku FROM ranked WHERE rn = 1""")
q("Latest order per customer", "For customers 1 to 50, show customer_id and the order_id of their most recent order "
  "(only customers who have one).", "ROW_NUMBER per customer, newest first.",
  """WITH r AS (SELECT customer_id, order_id, ROW_NUMBER() OVER
             (PARTITION BY customer_id ORDER BY ordered_at DESC, order_id DESC) AS rn
           FROM orders WHERE customer_id BETWEEN 1 AND 50)
SELECT customer_id, order_id FROM r WHERE rn = 1""")
q("Day over day", "For 1 to 7 November 2026 show day and the change in order count from the day before (the first day "
  "shows NULL). In day order.", "LAG(n) OVER (ORDER BY day) is yesterday's number.",
  """WITH daily AS (SELECT DATE(ordered_at) AS day, COUNT(*) AS n FROM orders
               WHERE ordered_at >= '2026-11-01' AND ordered_at < '2026-11-08' GROUP BY DATE(ordered_at))
SELECT day, n - LAG(n) OVER (ORDER BY day) FROM daily ORDER BY day""", ordered=True)
q("Share of revenue", "Show each category's share of all delivered revenue as a percentage with 1 decimal.",
  "SUM(x) * 100.0 / SUM(SUM(x)) OVER () divides each group by the grand total.",
  """SELECT p.category,
  ROUND(100.0 * SUM(i.unit_price_paise * i.quantity * (100 - i.discount_pct) / 100.0)
      / SUM(SUM(i.unit_price_paise * i.quantity * (100 - i.discount_pct) / 100.0)) OVER (), 1)
FROM orders o JOIN order_items i ON i.order_id = o.order_id JOIN products p ON p.product_id = i.product_id
WHERE o.status = 'delivered' GROUP BY p.category""")
q("Repeat buyers", "How many customers placed a second order within 7 days of their first?",
  "Number each customer's orders, then compare number 1 with number 2. julianday(a) - julianday(b) gives days.",
  """WITH n AS (SELECT customer_id, ordered_at, ROW_NUMBER() OVER
             (PARTITION BY customer_id ORDER BY ordered_at, order_id) AS rn FROM orders)
SELECT COUNT(*) FROM n a JOIN n b ON b.customer_id = a.customer_id AND a.rn = 1 AND b.rn = 2
WHERE julianday(b.ordered_at) - julianday(a.ordered_at) <= 7""")
q("Top 3 customers per city", "Show city, customer_id and total spend in paise for the 3 highest-spending customers "
  "in Pune and in Mumbai (exclude cancelled orders).", "SUM per customer first, RANK inside each city second.",
  """WITH spend AS (SELECT c.city, c.customer_id, SUM(o.total_paise) AS paise FROM customers c
               JOIN orders o ON o.customer_id = c.customer_id
               WHERE o.status <> 'cancelled' AND c.city IN ('Pune', 'Mumbai') GROUP BY c.city, c.customer_id),
r AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY city ORDER BY paise DESC, customer_id) AS rn FROM spend)
SELECT city, customer_id, paise FROM r WHERE rn <= 3""")
q("Seven-day moving average", "For 14 to 20 November 2026 show day and the average orders per day over that day and "
  "the 6 days before it, 2 decimals. In day order.", "AVG(n) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND "
  "CURRENT ROW). Filter the days after the window has been calculated.",
  """WITH daily AS (SELECT DATE(ordered_at) AS day, COUNT(*) AS n FROM orders GROUP BY DATE(ordered_at)),
m AS (SELECT day, ROUND(AVG(n) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) AS avg7 FROM daily)
SELECT day, avg7 FROM m WHERE day BETWEEN '2026-11-14' AND '2026-11-20' ORDER BY day""", ordered=True)
q("Does the header match the lines?", "Count orders whose total_paise differs from the sum of their rounded lines. "
  "Each line is ROUND(unit_price_paise * quantity * (100 - discount_pct) / 100.0).",
  "Sum lines per order in a CTE, join back, compare. In clean data the answer should be reassuring.",
  """WITH t AS (SELECT order_id, SUM(ROUND(unit_price_paise * quantity * (100 - discount_pct) / 100.0)) AS s
           FROM order_items GROUP BY order_id)
SELECT COUNT(*) FROM orders o JOIN t ON t.order_id = o.order_id WHERE ABS(o.total_paise - t.s) > 1""")

# ---- Level 4: legacy detective (33-40) - these run on the messy legacy database ----------------------
q("How many ways to say 'shipped'?", "[legacy] List every distinct ORD_STAT value, trimmed and in upper case, with its "
  "count.", "UPPER(TRIM(x)) before you group.",
  "SELECT UPPER(TRIM(ORD_STAT)), COUNT(*) FROM ORD_HDR GROUP BY UPPER(TRIM(ORD_STAT))", db=LEGACY)
q("Orphan orders", "[legacy] How many orders point to a customer that does not exist in CUST_MST?",
  "LEFT JOIN and look for NULL. The legacy database has no foreign keys, so nothing stopped this.",
  """SELECT COUNT(*) FROM ORD_HDR o LEFT JOIN (SELECT DISTINCT CUST_ID FROM CUST_MST) c ON c.CUST_ID = o.CUST_ID
WHERE c.CUST_ID IS NULL""", db=LEGACY)
q("Double-click customers", "[legacy] Show every CUST_ID that appears more than once in CUST_MST.",
  "GROUP BY with HAVING.", "SELECT CUST_ID FROM CUST_MST GROUP BY CUST_ID HAVING COUNT(*) > 1", db=LEGACY)
q("Impossible quantities", "[legacy] Show ORD_NO and QTY of every order line with a quantity of zero or less.",
  "One WHERE is enough.", "SELECT ORD_NO, QTY FROM ORD_DTL WHERE QTY <= 0", db=LEGACY)
q("Products that do not exist", "[legacy] Show ORD_NO of every order line whose PROD_CD is missing from PROD_MST.",
  "NOT EXISTS.", """SELECT ORD_NO FROM ORD_DTL d
WHERE NOT EXISTS (SELECT 1 FROM PROD_MST p WHERE p.PROD_CD = d.PROD_CD)""", db=LEGACY)
q("Money hiding in text", "[legacy] UNIT_PRC in PROD_MST is text, sometimes '₹1,299.00' or 'Rs. 1,299.00'. How many "
  "products have a price that is not a plain number? Ignore spaces around it.",
  "After TRIM, a plain price starts with a digit. SUBSTR(x, 1, 1) is the first character.",
  "SELECT COUNT(*) FROM PROD_MST WHERE SUBSTR(TRIM(UNIT_PRC), 1, 1) NOT BETWEEN '0' AND '9'", db=LEGACY)
q("Date styles", "[legacy] ORD_DT is text in several styles. Count orders by style: 'iso' has a '-' as its 5th "
  "character, 'slash' contains '/', 'compact' is exactly 14 characters with no '-' or '/' , everything else is 'other'.",
  "CASE with SUBSTR, LIKE and LENGTH, tested in that order.",
  """SELECT CASE WHEN SUBSTR(ORD_DT, 5, 1) = '-' THEN 'iso' WHEN ORD_DT LIKE '%/%' THEN 'slash'
            WHEN LENGTH(ORD_DT) = 14 AND ORD_DT NOT LIKE '%-%' THEN 'compact' ELSE 'other' END AS style, COUNT(*)
FROM ORD_HDR GROUP BY style""", db=LEGACY)
q("Find a safe bookmark", "[legacy] A nightly job must fetch only new rows. Show the highest ROW_VER in ORD_HDR and the "
  "number of orders with ROW_VER above 15000.", "ROW_VER only ever goes up, so it is a safe bookmark. LST_UPD_DT is "
  "text in four styles, so it is not.",
  "SELECT MAX(ROW_VER), SUM(CASE WHEN ROW_VER > 15000 THEN 1 ELSE 0 END) FROM ORD_HDR", db=LEGACY)
