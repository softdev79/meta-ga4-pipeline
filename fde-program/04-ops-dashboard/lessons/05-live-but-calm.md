# Lesson 4.5: Live, but calm

*Reading: 11 minutes. You need: lesson 4.4, and lesson 3.7.*

The backend sends every event through the WebSocket. Now the browser has to do something with it. The first idea: with each event, load everything again. On a normal day that works. In the sale with 35 orders a second the screen blinks like a disco, and the dashboards alone bring the server down.

## Small change now, full truth soon

We do two things with each event:

![What happens with an event in the browser](../images/live-update.png)

1. **At once**: change the one word that we know. "Order 105968 is now picking", so this row says *picking*. No request needed.
2. **Soon**: mark the lists as old, but at most **once per second**, no matter how many events come.

```ts
const refreshSoon = () => {
  refresh ??= setTimeout(() => {
    refresh = undefined;
    for (const key of ["kpis", "orders", "order", "stock"])
      void client.invalidateQueries({ queryKey: [key] });
  }, 1000);
};
```

`??=` means: only if nothing is there yet. If the alarm clock is already running, the event does not start a second one. A hundred events, one refresh.

Why not calculate the totals from the events? Because one lost event makes the sum wrong for ever. **The event says that something changed. The server says what is true.**

## Coming back

The line will break. The laptop sleeps, the server restarts, somebody walks into the lift. So the browser comes back by itself:

```ts
export function waitBefore(attempt: number, random = Math.random()): number {
  const most = Math.min(30_000, 1000 * 2 ** attempt);
  return most / 2 + (most / 2) * random;
}
```

You know this formula: longer each time, never more than 30 seconds, with dice. Without the dice all screens would come back in the same moment and knock over the server that has just stood up.

When it connects, it says the number of the last event that it saw:

```ts
socket.onopen = () => socket?.send(JSON.stringify({ token, after: last }));
```

The server sends what is missing. Or it says `reset`: "you missed too much", and we load everything fresh.

## Tell the truth about the line

In the bar at the top there is a small word: **Live**, or **Reconnecting**. It is the most honest element of the page. If the line is broken and the page says nothing, Arjun believes numbers from half an hour ago. An old number is not bad. An old number that looks new is.

## The same event twice

*At least once*, you remember. So the browser too must bear an event that comes twice:

```ts
old.some((e) => e.id === event.id) ? old : [event, ...old].slice(0, 30)
```

Is the number there already? Then do nothing. And keep only thirty. A list that grows all day eats the memory of the computer on the wall, which is never switched off.

## Try it

Open the overview, and in another window:

```bash
cd ../../03-platform-backend/project
python -m app.simulate --rate 4 --seconds 60
```

Watch the feed and the bars. Now stop the backend with Ctrl+C. What does the word at the top say? Look at the *Network* tab: how do the pauses between the tries grow? Start the backend again and wait.

## What goes wrong

- **Rows that jump under the mouse.** Arjun wants to click on the third row, a new order comes in at the top, and he opens the wrong one. Show it in the feed, and let the list move only when he is not in the middle of something.
- **Two lines.** React starts effects twice in development mode, to find missing cleaning. If you see two connections, your cleaning function is missing.
- **Sound and blinking for every event.** After an hour somebody switches the screen off.

## Remember

- Change the small thing at once, fetch the truth at most once per second.
- Come back with growing, random pauses, and say what you saw last.
- Show clearly when the picture is not live.

## Check yourself

**1. 300 events come within one second. How many times are the lists loaded?**

<details>
<summary>Answer</summary>

Once. The first event starts the clock, all others find it running.

</details>

**2. Why do we not count the orders in the browser with each event?**

<details>
<summary>Answer</summary>

One missed or double event and the number is wrong until the next reload, and nobody sees it. The server knows the right number.

</details>

**3. The server was away for ten minutes and 200 screens are waiting. What protects the server when it comes back?**

<details>
<summary>Answer</summary>

The random part of the waiting time. The screens come back spread over about half a minute, not all in the same second.

</details>

Next: [Lesson 4.6, Two people, one button](06-two-people-one-button.md)
