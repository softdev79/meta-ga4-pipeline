# Lesson 4.3: A page is a function

*Reading: 12 minutes. You need: lesson 4.2.*

The old way to build a page: you have the page, and you **change** it. "Find the third row, make it green, make the counter one smaller, and if the counter is zero, hide the box." After fifty such lines nobody knows any more what the page looks like when.

React turns this around. You write a function: **data goes in, the page comes out.** When the data changes, React calls the function again and changes only what is different.

```tsx
export function StatusPill({ status }: { status: Status }) {
  return <span className={`pill ${status}`}>{status}</span>;
}
```

This is a **component**. What looks like HTML in the middle of the code is called JSX. Curly brackets mean: here comes a value. You use your component like a new HTML word:

```tsx
<StatusPill status="paid" />
```

## Lego

A page is a component that is made of components:

![A page made of small functions](../images/components.png)

A list becomes many rows with `map`:

```tsx
{orders.map((order) => (
  <tr key={order.id}>
    <td>{order.id}</td>
    <td>{money(order.total_paise)}</td>
    <td><StatusPill status={order.status} /></td>
  </tr>
))}
```

The `key` tells React which row is which. Take the number of the order, not the position in the list. If a new order appears at the top, all positions move, and React mixes up the rows.

## Something that changes: state

Values that change while somebody uses the page are called **state**:

```tsx
const [text, setText] = useState("");
<input value={text} onChange={(event) => setText(event.target.value)} />
```

`text` is the value now. `setText` changes it **and** makes React draw again. Never change the value directly: `text = "abc"` changes nothing on the screen.

## The best state is no state

Beginners make a state for everything. Each one is something that can become wrong. Ask in this order:

1. **Can I calculate it?** The number of late orders is not a state. It is `orders.filter(isLate).length`.
2. **Does it belong to the server?** Orders are not your state. You only hold a copy (lesson 4.4).
3. **Does it belong into the address?** The filter "paid, Bhiwandi" does:

```text
http://localhost:5173/#orders?status=paid&warehouse=BHI
```

This is one of the most useful tricks in this module. Because the filter is in the address, the back button works, reloading works, and Arjun can send the link to a colleague, who sees exactly the same.

4. Only what is left is real state, like the text in a box that is not finished yet.

## Things on the side: effects

Sometimes a component must do something outside of React: open a WebSocket, start a clock. That belongs into `useEffect`:

```tsx
useEffect(() => {
  const update = () => setHash(location.hash);
  addEventListener("hashchange", update);
  return () => removeEventListener("hashchange", update);     // clean up
}, []);
```

What you return is the cleaning function. React calls it when the component disappears. If you forget it, the old listeners stay, and after an hour of clicking there are a hundred.

> [!WARNING]
> A true story from this dashboard. One line was: `useEffect(() => box.current?.scrollIntoView())`. Short arrow functions **return** their result. In older browsers `scrollIntoView` returns nothing. A new version of Chrome returned an object, React wanted to call it as a cleaning function, and the whole page turned white. All our tests were green, because the pretend browser in the tests was not the new Chrome. Write `{ }` around the body of an effect.

## Try it

In `src/pages/Overview.tsx`, add a box: `<Tile label="Orders in packing" value={...} />`. The number is already in `k.by_status`. Save, and look at the browser: Vite changes the page without a reload. Does the box need a state?

## What goes wrong

- **A copy of a calculated value in a state.** Now you must remember to change both.
- **An effect that loads data.** It is possible, and it has five traps. Use the tool of the next lesson.
- **A component with 600 lines.** When you cannot say in one sentence what it shows, cut it.

## Remember

- Data in, page out. You do not change the page, you change the data.
- First calculate, then the server, then the address, and state only at the end.
- Every effect cleans up after itself.

## Check yourself

**1. Why is the filter in the address and not in a `useState`?**

<details>
<summary>Answer</summary>

So reload, back button and shared links work. The address is a place that the browser and other people understand.

</details>

**2. What happens when you use the position in the list as `key`?**

<details>
<summary>Answer</summary>

When a row is added at the top, all positions move. React thinks that every row has changed, and half-filled boxes suddenly belong to another order.

</details>

**3. You have `orders` and want to show how many are cancelled. State?**

<details>
<summary>Answer</summary>

No. Calculate it while drawing. It can then never be different from the list.

</details>

Next: [Lesson 4.4, A copy that knows its age](04-a-copy-that-knows-its-age.md)
