# Lesson 3.1: An API is a promise

*Reading: 12 minutes. You need: Module 2.*

The night job runs. Every morning Arjun has a clean list, and Priya wants more: "The old system can only show orders. We need one that can **take** them. From the shop app, from the telephone desk, and next year from three partner shops."

Three different programs will talk to yours, and other people write them. They cannot call you every time they have a question. So the most important thing you build is not code. It is a promise: *send me this, and you get that.* Such a promise between programs is called an **API**.

![One backend, four kinds of visitors](../images/architecture.png)

## A shop window with five verbs

Our API speaks HTTP, like every web page. A request has a verb and an address:

| Request | Means |
|---|---|
| `GET /api/orders` | Show me orders |
| `GET /api/orders/106001` | Show me this one |
| `POST /api/orders` | Take a new order |
| `POST /api/orders/106001/status` | Move it to the next state |
| `POST /api/orders/106001/refunds` | Give money back |

`GET` only looks and changes nothing. Browsers, caches and curious programs repeat a `GET` whenever they like, so a `GET /cancel?id=5` will one day cancel an order because somebody opened a preview.

## Say no clearly

Most of the work is the word "no". Every answer has a number:

| Number | Means | Whose turn is it? |
|---|---|---|
| 200, 201 | Done, created | nobody's |
| 401 | I do not know you | log in |
| 403 | I know you, but you may not | ask somebody else |
| 404 | Does not exist | check the number |
| 409 | Not possible **in the present state** | reload and decide again |
| 422 | I do not understand this request | the programmer of the caller |
| 429, 503 | Not now | wait and try again |
| 500 | A bug on our side | us |

And every "no" has a body with a fixed `code` for programs and a sentence for people:

```json
{"code": "move_not_allowed",
 "detail": "An order that is 'placed' cannot become 'shipped'. Possible: cancelled, paid."}
```

The app decides by `code`. We may improve the sentence tomorrow, but the code stays.

## Let the machine check the shape

What a new order looks like stands in `schemas.py`, as a Pydantic model like in Module 2. FastAPI checks every request against it, before your code runs. Send nonsense:

```json
{"customer_id": 1, "payment_method": "gold", "lines": []}
```

You get both mistakes at once, and the place of each:

```text
body.payment_method  Input should be 'upi', 'card', 'cod' or 'netbanking'
body.lines           List should have at least 1 item after validation, not 0
```

From the same models FastAPI writes a documentation page. Start the server and open `http://localhost:8000/docs`. It can never be out of date, because it *is* the code.

## Never believe the caller about money

A beginner's order looks like this:

```json
{"sku": "MR-KIT-0058", "quantity": 2, "price": 1.00}
```

The price comes from the phone of the customer. Everybody can change what a phone sends. Two pans for one rupee, thank you.

In our API the app sends only **what** and **how many**. The server looks up the price. If somebody sends a price anyway, the request is refused, not quietly ignored: whoever sends it has misunderstood something, and should hear it.

**Rule: the client says what it wants. The server decides what is true.** Price, stock, rights, totals: always on the server.

## Pages

6,000 orders do not fit on one screen. We answer 50 and a bookmark:

```json
{"items": ["..."], "next_cursor": "105951"}
```

`GET /api/orders?cursor=105951` gives the next page. It is the bookmark from lesson 2.3, not a page number, and for the same reasons: page 1,000 is as fast as page 1, and new orders do not move the pages.

## Try it

```bash
cd fde-program/03-platform-backend/project
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m app.seed
uvicorn app.main:app --reload
```

Open `http://localhost:8000/docs`. Press *Authorize*? You need a token first. In lab 3.1 you get one.

## What goes wrong

- **200 with `"success": false`.** Every tool in the world (monitoring, retries, browsers) now thinks that all is well. Use the numbers.
- **500 for a mistake of the caller.** At night a phone rings because somebody typed a letter into a number field.
- **Changing a field name.** For you it is one line. For three partner shops it is a broken shop on Sunday. You may **add** fields. Take one away only after everybody has stopped using it.

## Remember

- An API is a promise to people whom you do not know.
- The numbers have meanings. 409 means "reload", 422 means "fix your code", 503 means "later".
- The client says what it wants. The server decides what is true.

## Check yourself

**1. An order is already shipped, and somebody wants to cancel it. Which number?**

<details>
<summary>Answer</summary>

409. The request is well written and the person may do it, but it does not fit the present state of the order.

</details>

**2. Why do we refuse an order that contains a price, and not simply ignore the price?**

<details>
<summary>Answer</summary>

The caller believes that the price counts. Ignored, the mistake is found weeks later. Refused, it is found in the first minute.

</details>

**3. What is the difference between 401 and 403?**

<details>
<summary>Answer</summary>

401: I do not know who you are, please log in. 403: I know who you are, and logging in again will not help.

</details>

Next: [Lesson 3.2, All or nothing](02-all-or-nothing.md)
