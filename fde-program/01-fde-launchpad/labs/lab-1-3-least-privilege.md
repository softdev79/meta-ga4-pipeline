# Lab 1.3: The smallest key

| | |
|---|---|
| **Time** | 90 minutes |
| **Cost** | 0. A real SQL Server runs on your computer, in a container |
| **You need** | Docker and about 2 GB of free memory. No Docker? See "Without Docker" below |
| **You learn** | Logins, roles, views, a procedure that writes a log, and how to prove all of it |

You are Harish today. A new engineer needs data from your database. You give them exactly what they need, and then you try to break your own rules.

## Step 1: Choose two passwords

```bash
cd fde-program/01-fde-launchpad/project
python -m pip install -r requirements.txt
cd legacy-db
cp .env.example .env
```

Open `.env` and write two passwords into it: one for the administrator (`SA_PASSWORD`), one for the new program (`INGEST_PASSWORD`). SQL Server wants at least eight letters, with capital and small letters, a digit and a sign.

Then check that Git does not see this file:

```bash
git status --short .        # .env must NOT appear here
```

## Step 2: Start the server and load the old data

```bash
python make_legacy.py --csv
docker compose up -d
python load_sqlserver.py
```

The first start downloads about 1.5 GB. The last command waits until the server is ready.

```text
  CUST_MST    2,020 rows
  PROD_MST      300 rows
  WH_MST          3 rows
  ORD_HDR    12,000 rows
  ORD_DTL    25,921 rows
  INV_STK       900 rows
Loaded MERIDIAN_LEGACY on 127.0.0.1:1433
```

Look at the last line. `127.0.0.1` means: only this computer can connect. In `docker-compose.yml` it says `127.0.0.1:1433:1433`. If you leave out the address, Docker opens the port for your whole network, and the firewall of your computer does not stop it.

## Step 3: Read the rules before you run them

Open [secure-access/01_least_privilege.sql](../project/secure-access/01_least_privilege.sql) and find the answers:

1. Which columns of the customer are **not** in the view `v_customer`?
2. Who has the rights, the login or the role?
3. What happens first in the procedure: writing the log or reading the customer?

## Step 4: Apply them and try to break them

```bash
cd ../secure-access
python apply_access.py
```

```text
Access rules applied. Now trying to break them as svc_meridian_ingest:

PASS  read the safe order view         allowed  (12000,)
PASS  read a masked customer           allowed  (1, 'a***@example.com', '500')
PASS  read the raw customer table      blocked  The SELECT permission was denied on the object 'CUST_MST' ...
PASS  get one contact, with a reason   allowed  (42, 'Ananya Shetty', ...)
PASS  get a contact, no reason         blocked  Give a real reason (10 characters or more). ...
PASS  read the audit log               blocked  The SELECT permission was denied on the object 'pii_access_log' ...
PASS  wipe the audit log               blocked  The DELETE permission was denied on the object 'pii_access_log' ...
PASS  change an order                  blocked  The SELECT permission was denied on the object 'ORD_HDR' ...
PASS  delete stock through the view    blocked  The DELETE permission was denied on the object 'v_stock' ...
PASS  create a table                   blocked  CREATE TABLE permission denied in database 'MERIDIAN_LEGACY' ...

Last entry in the audit log: ('svc_meridian_ingest', 42, 'Ticket 1187: parcel lost, call customer')
```

`PASS` with `blocked` is good news: the attack failed.

## Step 5: Make a mistake on purpose

A test is only worth something if it can fail. Add this line at the end of `01_least_privilege.sql`, in front of the last `GO`:

```sql
GRANT SELECT ON dbo.CUST_MST TO fde_reader;
```

Run `python apply_access.py` again. One line must now say `FAIL`. Which one, and what would it mean in real life?

Now take the line out again and run the script once more. It **still** says `FAIL`! Deleting a line from a script does not take a right away from the database. You must say it:

```sql
REVOKE SELECT ON dbo.CUST_MST FROM fde_reader;
```

Put this line in, run it, see ten times PASS, and take it out again. Remember this for the next audit: the script is not the truth, the database is.

## Step 6: One wish more

Arjun's team needs the name of the city for each warehouse. Add a sixth view `fde.v_warehouse` for `dbo.WH_MST`, give the role the right to read it, and add a test for it in `apply_access.py`.

## You are finished when

- [ ] you saw one FAIL that you made yourself, and you repaired it
- [ ] your sixth view works, with a test
- [ ] you can explain why the program can read a contact but not the customer table

## If something does not work

| What you see | What to do |
|---|---|
| `Create a .env file with SA_PASSWORD=...` | Step 1. The file must be in the folder `legacy-db` |
| The container stops after a few seconds | `docker logs meridian-legacy`. Mostly the password is too simple, or there is less than 2 GB of memory |
| `Login failed for user 'sa'` | You changed the password after the first start. Run `docker compose down -v` and begin with step 2 |
| `port is already allocated` | Another SQL Server is running. Stop it, or change the first `1433` in the compose file |
| A Mac with an M chip | In Docker Desktop, switch on "Use Rosetta for x86/amd64 emulation". It works for learning, but Microsoft does not support it officially |

## Without Docker

Read steps 3 to 5 and do them on paper: write the ten tests as a table with *allowed* or *blocked*. Or use the [workbench in the cloud](../../00-start-here/04-workbench.md), a Linux computer in your AWS account with Docker on it.

## Clean up

```bash
cd ../legacy-db
docker compose down -v        # -v also deletes the data
```
