# Lesson 6.2: A tool is a small contract

*Reading: 11 minutes. You need: lesson 6.1.*

A new colleague starts today. You put a machine in front of them with a button and the word `proc_rfnd_v2`. Good luck.

The model is a new colleague **every time**. It has never seen your code. It knows only what you write on the button.

## What the model sees

```python
@tool()
def track_parcel(self, order_id: OrderId) -> dict:
    """Ask the courier where the parcel of an order is: status, promised day, delivery day
    and the last scans. Works only after the order was shipped."""
```

Name, description, arguments. Out of these our program makes a form that every model understands, a **JSON Schema**. The description is not a comment for programmers. **It is a prompt.** The last sentence saves a wrong call in every second conversation.

For a good tool:

- **One clear job.** Not `manage_order` with a parameter `action`.
- **A name with a verb**, in the words of the users.
- **When to use it, and when not.** "For an existing order use track_parcel."
- **Few arguments**, each with an example.
- **A short answer.** Not 80 fields. The model reads (and you pay for) every one, on every following step.

## Errors are teachers

A program breaks on an error. A model can read it. So we never throw the error away, and we never show a stack trace. We say what to do next:

```text
get_orders {}             -> There is no tool called get_orders. tools: [check_refund, ...]
get_order {order_id: abc} -> Wrong arguments: order_id: Input should be a valid integer
```

The model reads it and corrects itself in the next step, very often. "Error 500" would only make it try the same thing again.

## The model never decides an amount

Here is the most important design decision of this module. Look at the arguments:

```python
def request_refund(self, order_id, reason, sku=None, has_photo=None)
```

What is missing? **The amount.** There is no field for it. If the model tries anyway:

```text
request_refund {order_id: 126, reason: late_delivery, amount: 4099}
-> Wrong arguments: amount: Extra inputs are not permitted
```

The model says *which order* and *why*. How much it is, [normal Python](../project/agent/refund_rules.py) decides, with the dates from our own systems:

```python
amount = min(order["total_paise"] * LATE_SHARE // 100, LATE_MOST)      # 10 %, at most ₹500
```

Whatever somebody writes into the chat, the biggest damage is a refund to which the customer has a right anyway. You can explain that to Grace in one sentence.

Remember it as a rule: **language to the model, numbers and rights to the code.**

## Read and change are two worlds

Five of our tools only read. One changes something, and even that one only makes a request. Every tool says which kind it is:

```python
@tool(changes_something=True)
def request_refund(...)
```

And the check is made **again** inside `request_refund`, although `check_refund` was called one step before. Between the two, somebody else may have paid. And the model could simply have skipped the first one.

## Try it

In lab 6.1 you write a tool of your own, `delivery_promise`. Write only its description now, two sentences. Give it to a person who does not know the project and ask: "When would you use this, and with what?"

## What goes wrong

- **Your whole API as tools.** 60 endpoints, 60 tools. An API is for programmers. A tool is for a task.
- **Data without a unit.** `amount: 40990`. Paise? Rupees? We give the model `₹409.90`, ready to copy.
- **Two tools that sound the same.** `search_order` and `find_order`. Even you would have to look it up.

## Remember

- The description is a prompt. The model reads nothing else.
- Errors say what to do next.
- Language to the model, numbers and rights to the code.

## Check yourself

**1. Why does `request_refund` have no field for the amount?**

<details>
<summary>Answer</summary>

Because then nobody can talk the model into another one. The rules in the code decide, from facts of our own systems.

</details>

**2. Why does the program check again what `check_refund` has already checked?**

<details>
<summary>Answer</summary>

Things can have changed since, and the model may not have called it at all. The tool that changes something must be safe alone.

</details>

**3. A tool returns the complete order with 80 fields. What is bad about this?**

<details>
<summary>Answer</summary>

It costs tokens in every further step, hides what is important, and shows the model personal data that it does not need.

</details>

Next: [Lesson 6.3, Whose hands are these?](03-whose-hands.md)
