# Data contract: orders from the old system

*Example for Meridian.*

| | |
|---|---|
| **Giver** | Harish Iyer, Infrastructure |
| **Taker** | You, FDE team |
| **Where it comes from** | Views `fde.v_order` and `fde.v_order_line` in `MERIDIAN_LEGACY`, login `svc_meridian_ingest`, read only |
| **How often, and until when** | Every night at 02:17, finished before 03:00, Indian time |
| **Valid from** | 9 December 2026 |

## What is in it

| Field | Means, in one sentence | Allowed values | May it be empty? | Private? |
|---|---|---|---|---|
| `ORD_NO` | Number of the order | whole number above 0, never used twice | no | no |
| `CUST_ID` | Who ordered | must exist in `v_customer` | no | yes, with the customer data |
| `ORD_DT` | When it was ordered, Indian time | five styles, always the day before the month, see `normalise.py` | no | no |
| `ORD_STAT` | State | 20 codes for 8 states, see the list in `normalise.py` | no | no |
| `TOT_AMT` | What the customer pays, in rupees | text with or without `Rs.`, `₹` and commas, at most two decimals | no | no |
| `WH_CD` | Warehouse | BLR, BHI, GGN | no | no |
| `ROW_VER` | Number of the last change | goes up with every change of the row | no | no |

## Rules that connect the fields

- The total is the sum of the lines after discount. One paisa of difference is allowed.
- Every order has at least one line, and every quantity is above 0.

## How we notice changes

- Bookmark: `ROW_VER`.
- Deleted rows: the old system does not delete orders, it sets the state to cancelled. We compare all numbers on the first Sunday of the month.

## When something is wrong

| | |
|---|---|
| How many bad records are normal? | about 2 percent |
| From how many do we stop? | 5 percent, after at least 200 records |
| Who decides about each kind of mistake? | Dates and quantities: Arjun. Totals: Grace. Unknown customers and products: Harish |
| Where is it corrected? | in the old system. The corrected row arrives by itself in the next night |

## Before somebody changes something

The giver tells the taker **five** working days before a field, a value or the time changes. *(Added after the new scanner in Bhiwandi.)*

Signed: Harish Iyer, 9 December 2026
