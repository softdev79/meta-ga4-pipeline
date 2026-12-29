# Lab 6.1: An agent in twenty lines

| | |
|---|---|
| **Time** | 90 minutes |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | Python 3.11 or newer, lessons 6.1 and 6.2 |
| **You learn** | What really happens inside an agent, and how to give it a new tool |

Nothing else must run for this lab. The **sandbox** is a small Meridian in memory, with one order for every story.

## Step 1: Start

```bash
cd fde-program/06-agents-integration/project
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m agent stories
```

You see the example orders. 126 came three days late, 128 is lost, 131 was never paid. Keep this list open.

## Step 2: Watch it think

```bash
python -m agent loop --sandbox "Where is order 121?"
python -m agent loop --sandbox "Order 126 came late. Can the customer get money back?"
```

```text
  step 1: get_order(order_id=121) -> Order 121 is shipped, ₹899
  step 2: track_parcel(order_id=121) -> Courier: on the way
Order 121 is shipped. It has 1 item(s) for ₹899. The courier says: on the way. The promised day is 2026-12-31.
```

(Your dates are different. The sandbox always lives today.)

Now guess the steps **before** you press Enter:

```bash
python -m agent loop --sandbox "What do we know about customer 13?"
python -m agent loop --sandbox "Order 128 never arrived, please refund it"
python -m agent loop --sandbox "Order 136 arrived late, please refund it"
```

Then open [loop.py](../project/agent/loop.py). 20 lines. Find the four comments with the numbers 1 to 4, and say aloud who does what: the model, or we?

## Step 3: Bad paper

What happens if the model writes nonsense on its paper? Start `python` and play the model yourself:

```python
from agent import sandbox
from agent.auth import Person
from agent.config import Settings
desk = sandbox.create(Settings()).desk(Person("sofia", "support"))

desk.call("get_orders", {})
desk.call("get_order", {"order_id": "abc"})
desk.call("request_refund", {"order_id": 126, "reason": "late_delivery", "amount": 4099})
```

```text
{'error': 'There is no tool called get_orders.', 'tools': ['check_refund', 'customer_history', ...]}
{'error': 'Wrong arguments: order_id: Input should be a valid integer, unable to parse string as an integer'}
{'error': 'Wrong arguments: amount: Extra inputs are not permitted'}
```

No crash, and each answer says how to do it better. The last one is the most important line of this module. Why?

## Step 4: A tool of your own

Kavya is often asked: "How long will it take to Nashik?" Give the agent the tool `delivery_promise`. The rule stands in the shipping policy, clauses 1.1 and 1.2. Open `agent/tools.py`.

First write the description yourself. Then compare with ours.

<details>
<summary>Our solution</summary>

Above the line `TRICKS = ...`:

```python
BIG_CITIES = {"Pune", "Mumbai", "Bengaluru", "Delhi", "Hyderabad", "Chennai", "Kolkata", "Ahmedabad", "Jaipur", "Kochi"}
```

In the class `Desk`, before `# ---- helpers`:

```python
    @tool()
    def delivery_promise(self, city: Annotated[str, Field(description="The city of the customer, for example Pune")]) -> dict:
        """Say how many days a delivery to a city takes. Use it for questions before an order. For an existing order use track_parcel."""
        fast = city.strip().title() in BIG_CITIES
        return {"city": city, "days": "2 to 4" if fast else "4 to 7",
                "policy": "Shipping and delivery 1.1" if fast else "Shipping and delivery 1.2"}
```

In the function `summary`, before `if out.get("approval_id")`:

```python
    if name == "delivery_promise":
        return f"{out['city']}: {out['days']} days"
```

</details>

Start `python` again (it still knows the old file) and call `desk.call("delivery_promise", {"city": "Nashik"})`:

```text
{'city': 'Nashik', 'days': '4 to 7', 'policy': 'Shipping and delivery 1.2'}
```

Then ask with a wrong argument, `{"town": "Nashik"}`. You did not write a single line for this error message. Where does it come from?

> [!NOTE]
> The offline brain does not use your tool by itself. It is a set of rules written by hand, and it knows only the paths that we wrote. A real language model reads your description and uses it. That is exactly the difference between the two. Step 5 shows it.

## Step 5: A real model (if your computer has 8 GB of memory)

```bash
ollama pull llama3.2:3b
AGENT_BRAIN=ollama python -m agent loop --sandbox "How long does a delivery to Nashik take?"
AGENT_BRAIN=ollama python -m agent loop --sandbox "Order 126 came late. Can the customer get money back?"
```

Does it take your tool? Does it take a detour? A small model makes mistakes, and that is good for learning: change one sentence in the description of a tool and watch how the behaviour changes. You have just done prompt engineering in the right place.

No Ollama? Lab 6.5 uses a model on AWS.

## You are finished when

- [ ] you can draw the loop from memory
- [ ] you can explain why there is no field for the amount
- [ ] your own tool answers for Pune and for Nashik
- [ ] `python -m pytest -q` still shows 65 passed

## If something does not work

| What you see | What to do |
|---|---|
| `No module named agent` | You are not in the folder `06-agents-integration/project` |
| `The Meridian backend does not answer` | You forgot `--sandbox` |
| Python still says *There is no tool called delivery_promise* | Leave Python and start it again |
| `Extra inputs are not permitted` for your own tool | The name of the argument is not `city` |

## Clean up

Nothing runs. Keep your tool, or take it back with `git checkout agent/tools.py`.

Next: [Lab 6.2, A refund with a person](lab-6-2-a-refund-with-a-person.md)
