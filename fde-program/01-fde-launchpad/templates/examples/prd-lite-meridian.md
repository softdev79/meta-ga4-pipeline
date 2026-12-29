# PRD-lite: Late orders on one page

**Problem.** Every morning Arjun's team finds out too late which orders are stuck, because the data leaves the old system only once a day. In October 420 orders left more than two days late. That cost 126,000 rupees in vouchers, and about one in ten of these customers never came back.

**For whom.** Arjun Mehta, warehouse operations. Today he prints a list at six and colours an Excel sheet by hand. The lorry leaves at two in the afternoon.

**How we know that it is solved**

| What we measure | Today | Goal | Until when | How we measure it |
|---|---|---|---|---|
| Orders that leave more than two days late, per month | 420 | under 140 | four weeks after the start | the query `late-orders.sql`, every Monday |
| When Arjun sees the late orders of the day | next day, 9:00 | same day, before 7:00 | first warehouse: 11 December | time of the last update on the page |

**In this phase**

1. New and changed orders of all three warehouses, every night, read only
2. One page: the orders that will be late today, the most urgent on top
3. A list of broken orders with the reason, for the person who can correct them

**Not in this phase**

1. Stock of the 42 shops
2. Changes in the old system
3. Names and phone numbers on the page

**What could go wrong**

| Risk | What we do about it |
|---|---|
| Reading makes the old server slow | Only new rows, small portions, only from 23:00 to 01:00, and Harish can switch us off |
| The team keeps using the Excel sheet | Arjun decides about the columns. We sit next to him for two mornings |
| We are not finished before the sale | Bhiwandi first. Every warehouse is useful alone |

**Open questions:** Which total is right when header and lines disagree? Grace Thomas, until Friday.

**Decision:** yes, if Harish agrees with the reading hours.     Priya Raman, 20 November 2026
