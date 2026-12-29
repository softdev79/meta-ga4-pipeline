-- Project 1, step 2: every order of the old system that we do not trust, with the reasons.
-- Run it:  python sql-gym/gym.py sql --legacy "$(cat solution/data-quality.sql)"
--
-- Each kind of mistake is one short query with the same two columns. UNION ALL puts them under each other.
WITH line AS (          -- the prices are texts: "Rs. 1,299.00", "₹1,299.00", " 1299.00 "
    SELECT ORD_NO, PROD_CD, QTY,
           ROUND(100 * CAST(REPLACE(REPLACE(REPLACE(TRIM(UNIT_PRC), 'Rs. ', ''), '₹', ''), ',', '') AS REAL)
                 * QTY * (100 - DISC_PCT) / 100) AS paise
    FROM ORD_DTL
),
header AS (
    SELECT ORD_NO, CUST_ID, TRIM(ORD_DT) AS day,
           ROUND(100 * CAST(REPLACE(REPLACE(REPLACE(TRIM(TOT_AMT), 'Rs. ', ''), '₹', ''), ',', '') AS REAL)) AS paise
    FROM ORD_HDR
),
problem AS (
    SELECT ORD_NO, 'customer does not exist' AS reason
    FROM header h WHERE NOT EXISTS (SELECT 1 FROM CUST_MST c WHERE c.CUST_ID = h.CUST_ID)
    UNION ALL
    SELECT ORD_NO, 'date that nobody can read'
    FROM header WHERE COALESCE(day, '') = '' OR day LIKE '00/%' OR day LIKE '31/02/%'
    UNION ALL
    SELECT DISTINCT ORD_NO, 'quantity is zero or less' FROM line WHERE QTY <= 0
    UNION ALL
    SELECT DISTINCT ORD_NO, 'product does not exist'
    FROM line l WHERE NOT EXISTS (SELECT 1 FROM PROD_MST p WHERE p.PROD_CD = l.PROD_CD)
    UNION ALL
    SELECT h.ORD_NO, 'total does not match the lines'          -- 5 paise of tolerance for rounding
    FROM header h JOIN (SELECT ORD_NO, SUM(paise) AS paise, MIN(QTY) AS smallest FROM line GROUP BY ORD_NO) s
      ON s.ORD_NO = h.ORD_NO
    WHERE ABS(h.paise - s.paise) > 5 AND s.smallest > 0        -- with a broken quantity the sum says nothing
)
SELECT reason, COUNT(*) AS orders FROM problem GROUP BY reason
UNION ALL
SELECT 'ALL TOGETHER, each order counted once', COUNT(DISTINCT ORD_NO) FROM problem
ORDER BY orders DESC;
