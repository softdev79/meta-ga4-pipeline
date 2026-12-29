# Lesson 6.8: One plug for everybody

*Reading: 9 minutes. You need: lesson 6.2.*

It gets around. The finance team uses a desktop assistant and wants to ask it about orders. The developers want it in their editor. A partner company has an agent of its own.

Three programs, six tools. Do you write 18 connections?

You remember the drawer full of chargers, one for each phone. Then came USB-C.

## MCP

The **Model Context Protocol** is this plug. One side is a **server** and offers something. The other side is a **client**, a program with a model inside. They agree on how to ask "What can you do?" and "Please do it."

A server can offer three things:

- **Tools**: something the model can call. Our six.
- **Resources**: something to read, for example the refund rules in short.
- **Prompts**: ready-made requests that a person picks from a menu, "Check a late parcel".

We wrote our tools once, with name, description and arguments. So the server is short: for each tool, open a door.

```python
for t in tools().values():
    hints = ToolAnnotations(read_only_hint=not t.changes_something, ...)
    server.add_tool(door(agent, who, t.name), name=t.name, description=t.description, annotations=hints)
```

## A program from somewhere else

[mcp_demo.py](../project/agent/mcp_demo.py) knows nothing about Meridian. It plugs in and asks:

```text
Connected to meridian-support. Tools:
  check_refund      only reads         Find out whether the rules allow a refund, how much it would be and ...
  customer_history  only reads         Read what the CRM knows about a customer: since when, number of ...
  get_order         only reads         Read one order: its status, the customer number, the items, what ...
  request_refund    changes something  Prepare a refund and ask a person to approve it. No money moves ...
  search_policy     only reads         Look up Meridian's written policies: returns, refunds, shipping, ...
  track_parcel      only reads         Ask the courier where the parcel of an order is: status, promised ...
```

It could be written in another language, by another company, next year.

## Two ways to plug in

- **On the same computer** (*stdio*): the client starts our server as a small program and talks to it over input and output. Good for a desktop assistant. The rights are those of the person who started it.
- **Over the network** (*streamable HTTP*): one server for everybody. Now you need all that you know from the web: HTTPS, a login for each call, limits, a log. Our server takes the same token as the dashboard.

## The plug does not check the electricity

USB-C carries power. It does not ask if the device is on fire. In the same way MCP carries calls, and security stays your job:

- `read_only_hint` is only a **hint**. A client may show a warning because of it. Nobody has to believe it.
- The person at the other end is a stranger to you. So rules, roles and approvals must be **inside** the tools. In ours they are, and a refund over MCP waits for Sofia like any other.
- When **you** plug in somebody else's server: its descriptions go into **your** model. A bad one can write orders in there. Take only servers that you trust, fix the version, and look at the tools again after each update.

## When not

If only your own program uses the tools, you do not need MCP. Our dashboard does not use it either: it calls the agent directly. A plug is worth it when there is more than one device.

## Try it

Look for the list of MCP servers of a product that you use every day. Which of its tools would you allow, and which only with a confirmation?

## What goes wrong

- **A server for the whole database**, with one tool `run_sql`. Very flexible, for everybody.
- **No login, because "it is only internal".** Then every program in the network is a support agent.
- **30 servers plugged in.** The model reads 400 descriptions before each answer, slowly and expensively.

## Remember

- MCP is a plug: one server, many programs.
- Safety must be inside the tools, not in the plug.
- A foreign server writes into your model. Choose it like an employee.

## Check yourself

**1. Which three things can an MCP server offer?**

<details>
<summary>Answer</summary>

Tools that the model calls, resources to read, and prompts that a person picks.

</details>

**2. A client ignores the hint "changes something" and calls `request_refund`. What happens?**

<details>
<summary>Answer</summary>

A request is made that waits for a person. The protection is in the tool and in the approval, not in the hint.

</details>

**3. When do you not need MCP?**

<details>
<summary>Answer</summary>

When only one program, your own, uses the tools. Then a normal function call is simpler.

</details>

Next: [Lesson 6.9, Does it behave?](09-does-it-behave.md)
