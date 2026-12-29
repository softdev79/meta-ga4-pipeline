# Lesson 2.8: Tests that find real mistakes

*Reading: 13 minutes. You need: lesson 2.7.*

"Can you add the new date style quickly?" asks Arjun. It is one line. You are sure that it works.

You were also sure last month, when you repaired the amounts and broke the discounts.

A test is a small program that checks your program. It does not get bored, it does not forget the special case from March, and it needs seven seconds. The word "sure" changes its meaning when 72 tests are green.

## The smallest test

Every function whose name begins with `test_`, in a file whose name begins with `test_`, is found by **pytest**:

```python
def test_a_good_price():
    assert parse_paise("₹1,299.00") == 129900
```

`assert` means "this must be true". Start it with:

```bash
python -m pytest
```

```text
70 passed, 2 skipped in 6.69s
```

The two skipped ones need a real server (SQL Server and PostgreSQL). They run when you give them an address.

## Many examples, one test

You do not want forty functions for forty dates. Give one test a list:

```python
@pytest.mark.parametrize("text", ["31/02/2026 10:00", "00/00/0000", "yesterday", "", None])
def test_impossible_dates_are_refused_not_guessed(text):
    with pytest.raises(ValueError, match="unreadable date"):
        parse_date(text)
```

Look at what is tested: not that it works, but that it **refuses**, and with the right words. Most real mistakes live there. Beginners test the sunny day. Bhiwandi sends rain.

## A small world of your own

To test the pipeline you do not need 12,000 orders. You need ten that you know by heart. In `conftest.py` we build them:

```python
def order(n, ver=None, **changes) -> dict:
    """A correct order: 2 kettles at 1,299.00 with 10% off = 2,338.20."""
    return {"ORD_NO": n, "CUST_ID": 1, "ORD_DT": "2026-11-02 14:05:00", "TOT_AMT": "2338.20", ..., **changes}
```

One correct order, and each test changes only the thing that it is about:

```python
def test_a_bad_order_is_parked_with_its_reasons(target, small_world):
    small_world["orders"][3] = order(4, CUST_ID=777)
    report = run(FakeSource(**small_world), target)
    assert (report.loaded, report.quarantined) == (12, 1)
    [(key, reasons)] = rows(target, "SELECT source_key, reasons FROM quarantine")
    assert key == "4" and json.loads(reasons) == ["CUST_ID: customer 777 does not exist"]
```

Read it aloud. *Given* a world where order 4 has an unknown customer. *When* the night runs. *Then* twelve records are loaded and one is parked, with this reason. **Given, when, then**: if a test does not read like this, it tests too much.

`target` and `small_world` are **fixtures**. pytest sees the name in the brackets, looks for a function with this name, and gives you a fresh result for every test. So no test can disturb another one.

`FakeSource` is a stand-in for the old database. It has the same two methods and an ordinary list behind it. That works because in lesson 2.2 we built the pipeline so that it does not know where the rows come from.

## Let the machine invent the examples

You think of ten examples. **Hypothesis** thinks of hundreds, and it is mean. You do not write an example but a rule that must always be true:

```python
@given(st.integers(min_value=0, max_value=10**11))
def test_money_survives_a_round_trip_in_every_style(paise):
    rupees = f"{paise // 100}.{paise % 100:02d}"
    assert parse_paise(rupees) == paise
```

"Take any amount, write it as text, read it back, and you must get the same amount."

What would have happened with the simple version, `int(float(text) * 100)`? We tried it. After a fraction of a second:

```text
E       AssertionError: assert 28 == 29
E        +  where 28 = parse_paise('0.29')
E       Failing test case: test_money(
E           paise=29,
E       )
```

Twenty-nine paise become twenty-eight. Hypothesis first finds some huge number that fails, and then it looks for the **smallest** one, so that you can understand it. No person would have written 0.29 as an example.

## Small ones and big ones

![Many small tests, a few big ones](../images/tests.png)

A small test tells you exactly which line is wrong. But a hundred good parts are not yet a good machine. So at the top there are a few big ones. The biggest takes the real old database, runs the whole night, and compares with a file that knows the truth, because we planted the mistakes ourselves:

```text
PASS  every broken order was caught
PASS  no good order was rejected
```

The second line is as important as the first. A checker that refuses everything catches every mistake too.

## Test first

When Arjun reports a mistake, do it in this order:

1. Write a test that shows the mistake. Run it. **It must fail.** If it is green, you have not understood the problem yet.
2. Repair the code until the test is green.
3. Run all the others.

Step 1 feels slow and is the fastest part. You know exactly when you are finished, and this mistake can never come back without somebody noticing. In lab 2.3 you do it with the new scanner.

## Try it

Break something on purpose. In `target.py`, find `excluded.row_ver >=` and turn it around: `excluded.row_ver <=`. It is one character. Now an old copy wins over a new one. Run the tests:

```bash
python -m pytest -q
```

```text
FAILED tests/test_pipeline.py::test_a_change_in_the_legacy_system_arrives_on_the_next_run
FAILED tests/test_pipeline.py::test_an_older_version_never_overwrites_a_newer_one
FAILED tests/test_pipeline.py::test_duplicate_customers_collapse_to_the_newest
```

Read only the names. They tell you what is broken before you have opened a single file. That is what good test names are for. Then put the character back.

## What goes wrong

- **A test that repeats the code.** `assert total == price * quantity` with the same formula as the program. If the formula is wrong, both are wrong. Calculate the example once by hand: 2 kettles at 1,299.00 with 10% off are 2,338.20.
- **Tests that need each other.** Test B works only after test A. One day somebody runs only B. Give each test its own fresh world.
- **100% of the lines are covered, and nothing is checked.** A test without a real `assert` only proves that the program does not crash.
- **A test that is red sometimes.** After two weeks nobody believes any red light. Find out why: usually it is the clock, the order, or real randomness.

## Remember

- Test the refusals, not only the sunny day.
- Small tests find the line, big tests find the gap between the parts.
- First a red test, then the repair.

## Check yourself

**1. Why does `test_a_bad_order_is_parked_with_its_reasons` check the text of the reason, and not only that one record is parked?**

<details>
<summary>Answer</summary>

The order could be parked for a wrong reason, for example because the date is broken in the example. The test would be green and prove nothing. And a person in Bhiwandi has to work with this text.

</details>

**2. What can Hypothesis do that a list of examples cannot?**

<details>
<summary>Answer</summary>

It tries hundreds of inputs that you would never think of, and then it shrinks a failure to the smallest example. You need a rule that is always true, for example "write and read back gives the same".

</details>

**3. You repair a mistake and all tests are green. But you did not write a new one. What is the problem?**

<details>
<summary>Answer</summary>

The tests were green before too, so none of them knows this mistake. The next change can bring it back, and nobody will notice.

</details>

Next: [Lesson 2.9, The file that proves itself](09-the-file-that-proves-itself.md)
