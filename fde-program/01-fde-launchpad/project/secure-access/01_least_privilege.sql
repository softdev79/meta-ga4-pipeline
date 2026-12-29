-- Give the ingestion service the smallest key that opens the doors it needs, and no others.
-- Run as an administrator on MERIDIAN_LEGACY. $(INGEST_PASSWORD) is filled in by apply_access.py.
--
-- What Harish (database owner) and Meera (security) agreed to in the site survey:
--   * the service may READ orders, order lines, products, stock and a customer view with no PII
--   * it may not read any base table, and it may not write anything
--   * real customer PII comes out one customer at a time, through a procedure that logs who asked and why

IF NOT EXISTS (SELECT 1 FROM sys.server_principals WHERE name = 'svc_meridian_ingest')
    CREATE LOGIN svc_meridian_ingest WITH PASSWORD = '$(INGEST_PASSWORD)', CHECK_POLICY = ON;
GO
IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = 'svc_meridian_ingest')
    CREATE USER svc_meridian_ingest FOR LOGIN svc_meridian_ingest;
GO
IF SCHEMA_ID('fde') IS NULL EXEC('CREATE SCHEMA fde AUTHORIZATION dbo');
GO

-- Views are the contract. The base tables can change; the views promise a stable, safe shape.
CREATE OR ALTER VIEW fde.v_customer AS
    SELECT CUST_ID, CITY, LEFT(PIN_CD, 3) AS PIN_AREA, STAT_FLG, ROW_VER,
           CASE WHEN EMAIL_ID IS NULL THEN NULL
                ELSE LEFT(LTRIM(LOWER(EMAIL_ID)), 1) + '***@' +
                     LTRIM(RTRIM(LOWER(SUBSTRING(EMAIL_ID, CHARINDEX('@', EMAIL_ID) + 1, 160)))) END AS EMAIL_MASKED
    FROM dbo.CUST_MST;
GO
CREATE OR ALTER VIEW fde.v_product     AS SELECT PROD_CD, PROD_DESC, CAT_CD, UNIT_PRC, ACTV_FLG, ROW_VER FROM dbo.PROD_MST;
GO
CREATE OR ALTER VIEW fde.v_order       AS SELECT ORD_NO, CUST_ID, ORD_DT, ORD_STAT, PAY_MODE, TOT_AMT, WH_CD, LST_UPD_DT, ROW_VER FROM dbo.ORD_HDR;
GO
CREATE OR ALTER VIEW fde.v_order_line  AS SELECT ORD_NO, LINE_NO, PROD_CD, QTY, UNIT_PRC, DISC_PCT FROM dbo.ORD_DTL;
GO
CREATE OR ALTER VIEW fde.v_stock       AS SELECT WH_CD, PROD_CD, QTY_ON_HAND, QTY_RSVD, LST_UPD_DT, ROW_VER FROM dbo.INV_STK;
GO

-- Roles, not people, hold permissions. Adding or removing a person is then one line.
IF DATABASE_PRINCIPAL_ID('fde_reader') IS NULL CREATE ROLE fde_reader;
GO
GRANT SELECT ON fde.v_customer    TO fde_reader;
GRANT SELECT ON fde.v_product     TO fde_reader;
GRANT SELECT ON fde.v_order       TO fde_reader;
GRANT SELECT ON fde.v_order_line  TO fde_reader;
GRANT SELECT ON fde.v_stock       TO fde_reader;
ALTER ROLE fde_reader ADD MEMBER svc_meridian_ingest;
GO

-- The secure way to REACH customer PII when support truly needs it:
-- one customer at a time, with a written reason, and a log entry the caller cannot edit.
IF OBJECT_ID('fde.pii_access_log') IS NULL
    CREATE TABLE fde.pii_access_log (
        log_id     INT IDENTITY PRIMARY KEY,
        read_at    DATETIME2     NOT NULL DEFAULT SYSUTCDATETIME(),
        read_by    SYSNAME       NOT NULL DEFAULT ORIGINAL_LOGIN(),
        cust_id    INT           NOT NULL,
        reason     NVARCHAR(200) NOT NULL
    );
GO
CREATE OR ALTER PROCEDURE fde.usp_customer_contact @cust_id INT, @reason NVARCHAR(200) AS
BEGIN
    SET NOCOUNT ON;
    IF LEN(LTRIM(RTRIM(ISNULL(@reason, '')))) < 10
        THROW 50001, 'Give a real reason (10 characters or more). It is kept in the audit log.', 1;
    -- Log first, read second. If the log fails, no data comes out.
    INSERT INTO fde.pii_access_log (cust_id, reason) VALUES (@cust_id, @reason);
    SELECT TOP (1) CUST_ID, CUST_NM, LTRIM(RTRIM(LOWER(EMAIL_ID))) AS EMAIL, PHONE_NO
    FROM dbo.CUST_MST WHERE CUST_ID = @cust_id ORDER BY ROW_VER DESC;
END;
GO
-- The caller may run the procedure but holds no rights on the tables behind it (SQL Server calls this ownership chaining).
GRANT EXECUTE ON fde.usp_customer_contact TO fde_reader;
GO
