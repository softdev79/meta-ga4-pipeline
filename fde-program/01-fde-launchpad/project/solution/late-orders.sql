-- Project 1, step 3: the ten lines that Arjun needs in the morning (clean database).
-- Run it:  python sql-gym/gym.py sql "$(cat solution/late-orders.sql)"
--
-- "Late" means, in Arjun's words: the customer has paid, the parcel is still in the house, and it is older than a day.
-- An order that is paid on delivery needs no payment, so it counts from the moment it was placed.
WITH today AS (SELECT MAX(ordered_at) AS now FROM orders),       -- our practice data ends here. In real life: CURRENT_TIMESTAMP
waiting AS (
    SELECT o.order_id, w.code AS warehouse, o.status,
           CAST((julianday(t.now) - julianday(o.ordered_at)) * 24 AS INTEGER) AS hours_old,
           o.total_paise / 100.0 AS rupees
    FROM orders o
    JOIN warehouses w ON w.warehouse_id = o.warehouse_id
    CROSS JOIN today t
    WHERE o.status IN ('paid', 'picking', 'packed')
       OR (o.status = 'placed' AND o.payment_method = 'cod')
)
SELECT * FROM waiting WHERE hours_old >= 24 ORDER BY hours_old DESC, rupees DESC LIMIT 10;
