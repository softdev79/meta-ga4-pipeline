# Lesson 2.4: Never guess

*Reading: 13 minutes. You need: lesson 2.3.*

What day is `03/04/2026`?

In Pune it is the third of April. In Chicago it is the fourth of March. There are Python libraries that read nearly every date in the world, and they give you an answer here too. They do not ask. They guess.

A wrong date that looks right is far more expensive than a missing one. If a date is missing, somebody asks. If it is wrong, forty orders get packed on the wrong day, and three months later a report is wrong by eleven million, and nobody goes looking for it, because **nothing looks broken**.

So this lesson has only one rule: **turn it into a clean value, or say clearly why that is impossible.**

## Four ways to write a date

In the old database, the date is a text. People and machines have written it in four styles:

```text
2026-11-20 14:05:00
20/11/2026 14:05
20-NOV-2026 14:05
20261120140500
```

You could solve this with cleverness. Solve it with a list:

```python
DATE_FORMATS = ("%Y-%m-%d %H:%M:%S", "%d/%m/%Y %H:%M", "%d-%b-%Y %H:%M", "%Y%m%d%H%M%S")

def parse_date(text: str | None) -> datetime:
    value = (text or "").strip()
    for pattern in DATE_FORMATS:
        try:
            return datetime.strptime(value, pattern)
        except ValueError:
            continue
    raise ValueError(f"unreadable date {text!r}")
```

This is a **closed list**. It knows four styles, and everything else is an error. It also knows that the day comes first, because you asked Harish and he looked it up. A question of ten seconds, and nobody has to guess for the next five years.

Look at the last line. The error contains the value: `unreadable date '31/02/2026 10:00'`. The person who reads it at eight in the morning knows at once what is wrong. "Invalid input" would cost them an hour.

## Money is not a float

Open Python and type:

```python
>>> 4.35 * 100
434.99999999999994
>>> 0.1 + 0.2
0.30000000000000004
```

This is not a bug. A computer stores a `float` in binary, and in binary 4.35 has no exact form, like one third has none in decimal: 0.3333… For distances and temperatures this does not matter. For money it does. `int(4.35 * 100)` is 434. One paisa is gone, and Grace from Finance finds every single paisa.

```python
def parse_paise(text) -> int:
    cleaned = re.sub(r"(?i)rs\.?|₹|,|\s", "", str(text if text is not None else ""))
    try:
        rupees = Decimal(cleaned)
    except InvalidOperation:
        raise ValueError(f"unreadable amount {text!r}") from None
    paise = rupees * 100
    if paise != paise.to_integral_value():
        raise ValueError(f"amount {text!r} has more than two decimals")
    return int(paise)
```

First it removes the decoration: `Rs.`, `₹`, commas, spaces. Then `Decimal` calculates the way you learned it in school, exactly. At the end there is a whole number of paise, and whole numbers are always exact.

Three decimals? Then we do not round. Somebody has typed something strange, and we want to know it.

**Remember this for your whole career: money is an integer in the smallest unit.** All modules of this program do it like that.

## Twenty codes for eight states

In Module 1 you found 20 ways to write the state of an order: `S`, `SHP`, `SHIPPED`, `s `. The solution is a dictionary again:

```python
STATUS = {"N": "placed", "NEW": "placed", "S": "shipped", "SHP": "shipped", "SHIPPED": "shipped", ...}
```

A code that is not in the list is an error with a name: `unknown order status 'XX'`. You could write `STATUS.get(key, "placed")`, and it would never fail. And on the day when the old system invents the code `HOLD`, five hundred stopped orders would go to the warehouse as new ones.

## The contract

Now you can read single values. What does a whole correct order look like? We write it down once, in a form that a machine can check. For this we use **pydantic**:

```python
class Order(Record):
    order_id: int = Field(alias="ORD_NO", gt=0)
    customer_id: int = Field(alias="CUST_ID")
    ordered_at: LegacyDate = Field(alias="ORD_DT")
    status: Status = Field(alias="ORD_STAT")
    total_paise: Paise = Field(alias="TOT_AMT", ge=0)
    lines: list[OrderLine] = Field(min_length=1)

    @model_validator(mode="after")
    def header_matches_lines(self):
        expected = sum(line.total_paise for line in self.lines)
        if abs(expected - self.total_paise) > 1:                 # one paisa of rounding is fine
            raise ValueError(f"header total {self.total_paise} does not match lines {expected}")
        return self
```

Read it like a contract:

- `alias="ORD_NO"`: outside it is called `ORD_NO`, inside `order_id`. The ugly old names end at this door.
- `gt=0`: *greater than* zero. An order number of -5 does not exist.
- `LegacyDate`, `Paise`, `Status`: our own three functions, plugged in as types.
- `min_length=1`: an order without a line is no order.
- The last part compares fields with each other. It finds the 98 orders whose total does not fit.

This file is also the best documentation of the data that Meridian has ever had. Print it and discuss it with Harish. In many companies this is the first time that somebody writes down what is allowed.

## All reasons at once

![Three gates: readable, known, does it add up](../images/check.png)

An order has a bad date **and** an unknown product. If you stop at the first reason, Bhiwandi corrects the date today, and tomorrow the same order comes back because of the product. After the third round nobody helps you any more.

pydantic collects all problems of a record. We make short sentences out of them:

```text
orders 100016: lines.0.QTY: Input should be greater than 0
orders 100152: header total 44000 does not match lines 54000
orders 100167: ORD_DT: unreadable date '31/02/2026 10:00'
```

## Try it

```bash
python - <<'PY'
from meridian_ingest.normalise import parse_date, parse_paise, parse_status
print(parse_date("20-NOV-2026 14:05"), parse_paise("Rs. 1,299.00"), parse_status("shp "))
for bad in ("31/02/2026 10:00", "03/2026", ""):
    try: parse_date(bad)
    except ValueError as err: print(err)
PY
```

```text
2026-11-20 14:05:00 129900 shipped
unreadable date '31/02/2026 10:00'
unreadable date '03/2026'
unreadable date ''
```

## What goes wrong

- **A default value for everything.** `date or today()`, `status or "placed"`, `city or "Pune"`. The program never fails, and the data is slowly filled with inventions.
- **The time zone is forgotten.** The old system writes the time of India without saying so. Write it into the contract. When the platform later stores world time (UTC), somebody must know where the 5 hours 30 minutes come from.
- **Rounding on the way.** Calculate with whole paise, round once, at the end, with a rule that Finance has confirmed.

## Remember

- A closed list of what you know. Everything else is an error that shows the value.
- Money is a whole number of paise. Never a float.
- Write down what a correct record is, and report every reason at once.

## Check yourself

**1. A library reads all four date styles without your list. Why do we not use it?**

<details>
<summary>Answer</summary>

It also reads everything else, and it guesses when a date has two meanings. You would never learn that Bhiwandi has a new style, or that somebody writes the month first.

</details>

**2. Why does `parse_paise` refuse `12.345` and not round it to `12.35`?**

<details>
<summary>Answer</summary>

There are no thousandths of a rupee. Somebody has made a mistake, maybe the point is in the wrong place and 12,345 was meant. Rounding would hide that.

</details>

**3. A new code `HOLD` appears for the state of an order. What does our program do, and what do you do?**

<details>
<summary>Answer</summary>

It parks each such order with the reason `unknown order status 'HOLD'`. You ask Arjun what it means, add one line to the dictionary with a test, and let the parked records be checked again.

</details>

Next: [Lesson 2.5, A place for bad records](05-a-place-for-bad-records.md)
