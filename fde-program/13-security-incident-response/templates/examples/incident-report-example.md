# Incident report: Orders of other customers visible (example)

*Invented, and a different incident from the one in lab 13.6. Look at the tone: short, exact, nothing hidden.*

**Written by:** the FDE · **Version 2, 9 September 2027, 16:10 IST** · **Next version:** 10 September, 12:00

## In three sentences

After the release of 9 September, 10:02, logged-in customers could see orders of other customers if they changed the number in the address (certain). A customer told us at 11:20, and at 11:41 we had gone back to the old release (certain). 14 orders of 14 people were opened by three accounts; two of the three were curious, one was the customer who told us (we think).

## The clock

| Time (IST) | What | How we know |
|---|---|---|
| 10:02 | Release with the mistake | GitHub, release 118 |
| 10:47 | First foreign order opened | log of the API |
| 11:20 | A customer calls, Kavya tells us. **We noticed** | phone list of the support |
| 11:41 | Old release is back, checked with two test accounts | GitHub, journal |

**Six hours after noticing:** 17:20 · **72 hours after noticing:** 12 September, 11:20

## The way in

A new page asked for the order by number, and the check "is it yours?" was missing. The test had only *one* customer, so it was green.

## What did they do?

| What | Worked? | Where |
|---|---|---|
| Opened 14 foreign orders | yes | `/api/orders/{id}` |
| Tried numbers one after the other (account C, 40 requests) | 11 of the 14 | the same |
| Changed something | no, the page only reads | |

## Data

- **Which data:** name, address, phone number, things ordered. No payment data: they are not in this answer (certain, see `schemas.py`)
- **How many people:** 14 (certain, counted from the log, list with Meera)
- **Not affected, and how we know:** all other orders. The log contains each request with user and number

## What have we done?

- [x] Old release · 11:41
- [x] Account C blocked, evidence kept · 12:05
- [x] Log copied · 12:10
- [x] All other addresses with a number in them checked with two accounts · 14:30, no second hole

## What is still open?

Did account C keep the pictures? We have written to the person.

## Who has been told?

| Who | When | By whom |
|---|---|---|
| Priya Raman | 11:31 | FDE, phone |
| CERT-In | 14:55 | Meera Nair |
| Data Protection Board | 15:40, first message | Meera Nair, with the lawyer |
| Support team | 15:00 | Sofia Khan |
| 14 people concerned | 15:30, by e-mail and phone | Sofia Khan |
