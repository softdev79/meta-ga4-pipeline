# Lesson 4.1: Five seconds

*Reading: 10 minutes. You need: Module 3.*

You are proud of your API. You show Arjun the page `/docs` with its forty green and blue lines. He nods politely. Then he goes back to his Excel sheet.

For the people at Meridian, the screen **is** the product. Everything behind it is invisible. If the screen is confusing, your clean transactions help nobody.

## Watch before you draw

You sit next to Arjun from 07:45 to 09:00 and say nothing. You write down:

- 07:58 He opens the list. He scrolls to the oldest orders, always.
- 08:05 He calls Bhiwandi: "How many do you have in packing?" He asks this four times until nine.
- 08:20 He copies an order number by hand from one window into another.
- 08:40 A customer wants to cancel. He has to ask somebody if it is still possible.

None of this stood in a requirement. But now you know what the first page must show: **what is late, where the orders are stuck, and what has just happened.** And that every number must be a door to the orders behind it.

![The first page of the dashboard](../images/screen-overview.jpg)

## The five-second test

Show somebody the screen for five seconds. Close it. Ask: "What is wrong in the warehouse today?"

If they can answer, the page is good. If they say "there were many numbers", it is not. On our page two boxes are orange and carry the words *needs attention*. Everything else is quiet. **When everything shouts, nobody is heard.**

Some rules that follow:

- **Few numbers.** Five boxes, not twenty. A number that changes no decision goes away.
- **The words of the user.** Arjun says "hand to courier", so the button is called that. Not `SET_STATUS_SHIPPED`.
- **Every number leads somewhere.** Click on "Late orders", and you see them.
- **Say when there is nothing.** "No orders match these filters." An empty white page looks broken.

## Four states, not one

You will draw the page as it looks on a good day. But each part has four states, and beginners build only the first:

| State | What the user sees |
|---|---|
| Here is the data | the table |
| Still loading | grey bars in the shape of the table, so that nothing jumps later |
| There is nothing | a sentence that says so |
| It went wrong | what happened, and what they can do |

## How it is built

![From the browser to the backend](../images/parts.png)

The dashboard is a program that runs **in the browser of Arjun**. The server only sends a few files. After that, the program talks to the API from Module 3 by itself. We write it in **TypeScript** with **React**. Both come in the next two lessons.

And remember what that means: the code is on his computer. He can read it and change it. So no secret and no rule that must hold may live there. The buttons are politeness. The protection is on the server.

## Try it

Two windows, both servers:

```bash
cd fde-program/03-platform-backend/project && uvicorn app.main:app          # window 1
cd fde-program/04-ops-dashboard/project && npm install && npm run dev       # window 2
```

Open `http://localhost:5173` and sign in as `arjun` with `meridian-demo`. Then do the five-second test with somebody who has never seen it.

## What goes wrong

- **Asking "What do you want on the page?"** People answer with a list of everything. Ask: "What did you do this morning, and what did you look at?"
- **A pie chart because it looks good.** Which decision does it help?
- **Building all pages before showing one.** Show the first one after two days, ugly. The talk about it is worth more than two weeks of polishing.

## Remember

- Watch the person at work before you draw.
- What must they see in five seconds? The rest is quiet.
- Four states: data, loading, empty, error.

## Check yourself

**1. Priya wants a chart with "orders of the last three years" on Arjun's first page. What do you ask?**

<details>
<summary>Answer</summary>

"Who looks at it, how often, and what do they decide then?" It is probably useful, for Priya, once a month, on her own page.

</details>

**2. Why does the loading state have the shape of the table?**

<details>
<summary>Answer</summary>

So nothing jumps when the data arrives. A page that jumps makes people click on the wrong thing.

</details>

**3. May the browser decide who is allowed to refund?**

<details>
<summary>Answer</summary>

It may hide the button, to be helpful. The decision is made on the server, because everything in the browser can be changed by the user.

</details>

Next: [Lesson 4.2, Mistakes before the start](02-mistakes-before-the-start.md)
