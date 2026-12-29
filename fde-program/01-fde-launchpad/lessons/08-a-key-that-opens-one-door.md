# Lesson 1.8: A key that opens only one door

*Reading: 14 minutes. You need: lesson 1.7.*

Last year another company worked for Meridian. On their second day they asked Harish for the administrator password. "It is only for a week," they said.

Harish said no. They worked around it, the project took eight months, and nothing came out of it.

The names, telephone numbers and birthdays of all customers are in that database. This is called **PII**, *personally identifiable information*: data that belongs to a person and not to a company. If it gets lost, you cannot make it good again. You can change a password. Nobody can change their birthday.

Your question is not "How do I get in?" It is: **"What is the least that I need, and how can the owner see that it is not more?"**

## First: how do you get to the room?

The database stands behind a firewall. It is a SQL Server 2014, and there have been no security updates since July 2024. An open door from the internet to such a machine is found in minutes, by programs that do nothing else all day.

![Three ways to the data in the locked room](../images/locked-room.png)

Turn the direction around. **A small program lives inside the network. It opens the connection to the outside, nobody opens one to the inside.** You use this every day: your phone at home gets messages, although nobody can call into your router. The firewall needs no new hole. Harish can switch the program off alone, whenever he wants.

On AWS the same idea is called *Session Manager*. The server asks AWS "Is there something for me?", and you talk to it through that connection. In lab 1.4 you build a database with **zero** open ports and still work with it.

## Second: what may you do inside?

![The smallest key that opens the doors you need](../images/least-privilege.png)

We give the program its own login, `svc_meridian_ingest`. Not Harish's, not one that three programs share. Then we give it exactly this:

**Five views.** A view is a saved query that looks like a table. It is the contract between the old system and you. Harish can change his tables, and as long as the view looks the same, your program does not notice.

```sql
CREATE OR ALTER VIEW fde.v_customer AS
    SELECT CUST_ID, CITY, LEFT(PIN_CD, 3) AS PIN_AREA, STAT_FLG, ROW_VER,
           ... AS EMAIL_MASKED            -- a***@example.com
    FROM dbo.CUST_MST;
```

There is no name in it, no telephone number, no birthday. The pin code has three digits: enough for "which region", not enough for "which street". What is not in the view cannot be stolen through the view.

**One procedure for real contact data.** Sometimes Sofia must call a customer because a parcel is lost. For that there is one small door:

```sql
CREATE OR ALTER PROCEDURE fde.usp_customer_contact @cust_id INT, @reason NVARCHAR(200) AS
BEGIN
    IF LEN(LTRIM(RTRIM(ISNULL(@reason, '')))) < 10
        THROW 50001, 'Give a real reason (10 characters or more). It is kept in the audit log.', 1;
    INSERT INTO fde.pii_access_log (cust_id, reason) VALUES (@cust_id, @reason);   -- log first
    SELECT TOP (1) CUST_ID, CUST_NM, ... FROM dbo.CUST_MST WHERE CUST_ID = @cust_id ...;
END;
```

One customer at a time, with a reason, and the log is written **before** the data comes out. If the log fails, there is no data. A thief with this password would need 2,000 calls to get 2,000 customers, and each call stands in the log.

**A role between the login and the rights.** The rights belong to the role `fde_reader`, and the login is a member of it. When you leave the project, Harish removes one member and is finished.

## Third: prove it

A permission that you never tested is a hope. Our script logs in as the program and tries to break the rules:

```text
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

Show this list to Harish and Meera. Ten lines say more than a promise. You run it in lab 1.3.

## The questions Meera will ask

Before she says yes, she wants three things in writing. Prepare them, and the meeting takes ten minutes:

1. **What for?** "To show late orders to the warehouse."
2. **For how long?** "Masked data 90 days, contact data is never stored."
3. **Who can see it?** "Arjun's team of six. The list of who looked is kept for a year."

India has a law for this, the Digital Personal Data Protection Act, and most countries have a similar one. You learn the details in Module 13. The idea is old and simple: take only what you need, say why, and delete it when you are finished.

## What goes wrong

- **"We need everything, just in case."** Then you must also protect everything. Start with five views and ask for the sixth when you need it.
- **The password stands in the code.** One push to GitHub, and the whole world has it. In this program passwords live in a file `.env` that Git ignores, and later in the parameter store of AWS.
- **A shared login.** When something happens, the log says "app_user", and nobody knows who it was.
- **Test data are a copy of the real data.** Make invented people for tests. All names in this program are invented.

## Remember

- Inside goes out. Nobody comes in.
- Own login, own role, only views, no names in them.
- Contact data one by one, with a reason, logged first.
- Test what must **not** work.

## Check yourself

**1. Why views, and not simply the right to read the tables?**

<details>
<summary>Answer</summary>

The view shows only the columns you agreed on, so private data stays inside. And it is a stable contract: the owner can change the tables behind it without breaking your program.

</details>

**2. The program has no right to read `CUST_MST`. How can the procedure read it?**

<details>
<summary>Answer</summary>

The procedure and the table have the same owner. SQL Server checks only if you may run the procedure (*ownership chaining*). So the program can do exactly what the procedure does, and nothing more.

</details>

**3. Somebody steals the password of `svc_meridian_ingest`. What can they do, and what do you do?**

<details>
<summary>Answer</summary>

From the internet: nothing, there is no open door. Inside the network they could read five views without names, and ask for single contacts, which are logged. You disable the login, make a new password, read the log, and tell Meera.

</details>

You have finished the lessons. Go on with the [labs](../labs/) and then the [project](../project/README.md).
