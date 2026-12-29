# Site survey: Meridian Retail, third week of November 2026

*An example. Everything here comes from the case "The locked room" in the FDE Lab. Read it after you have played.*

**In one sentence:** Priya and Arjun see a stuck order only the next morning, because the data leaves the old system once a day as an Excel sheet. In October 420 orders left more than two days late, which cost 126,000 rupees in vouchers, and about one in ten of these customers never came back.

## People

| Name | Role | Wants | Can say no to | Reached how, when |
|---|---|---|---|---|
| Priya Raman | VP Operations, sponsor | To know today what is wrong today | The project and the money | Short, before the board meeting |
| Harish Iyer | Head of Infrastructure, owns the old database | That nobody touches his server | Every kind of access | Mornings. Away in the week of the festival |
| Arjun Mehta | Warehouse Operations Manager | Ten lines before 11:00 with the orders that will be late | Nothing officially. If he does not use it, it is dead | In the hall, from six in the morning |
| Meera Nair | Information Security | To know who looked at customer data | Everything with customer data | In writing, she needs some days |

## Systems

| System | Version, age | What depends on it | Who repairs it at night |
|---|---|---|---|
| MRDSQL01 | SQL Server 2014, no support since July 2024 | Tills of 42 shops, 3 warehouses, all invoices | Harish and one colleague |
| Arjun's Excel sheet | Lives on one computer | The daily work with late orders | Nobody. Only Arjun and Ramesh know the colours |

## Data

| Data | Where is it born? | How much? | Counted problems |
|---|---|---|---|
| Orders | Shops, website, typed by hand in Bhiwandi | 12,000 in the sample | 238 broken (query `data-quality.sql`) |
| Customers | Website, shops | 2,020 rows | 20 twice, 45 without e-mail |
| Daily export | Excel by e-mail at 9:00 to 31 people | 634 rows in our sample | 39 dates that nobody can read, 14 orders twice, Bhiwandi written in 4 ways |

## Access

- The way in that is allowed: a program inside the network reads, and sends out encrypted.
- Forbidden: every open port from the internet, the administrator password.
- Logins that we need: `svc_meridian_ingest`, five views. Harish creates it until Wednesday.

## Quiet hours and dates

- Read from 23:00 to 01:00. From 01:00 to 04:00 the server makes its backup and its sums. During the day it is at its limit.
- Two weeks before the sale nobody may change anything.
- The big sale for Republic Day begins in ten weeks, on 26 January. Then three shifts and forty extra people work in the warehouses.

## Rules

- Names, phone numbers and addresses only with a written reason, a time limit and a list of who sees them.
- Real customer data stays in India. Invented test data may be anywhere.
- A log of who looked at customer data, kept for one year.

## Contradictions

| One person says | Another one says | How we find out |
|---|---|---|
| Harish: the data is clean, the program checks it | Arjun: in Bhiwandi we type the date, I have seen a 31st of February | We counted: 238 of 12,000. We show both the same list |

## Open questions

| Question | Who knows it? | Until when |
|---|---|---|
| When header and lines disagree about the total, which one is right? | Grace Thomas, Finance | Friday |
| May the daily Excel mail to 31 people stop when the screen works? | Meera, Priya | Friday |
