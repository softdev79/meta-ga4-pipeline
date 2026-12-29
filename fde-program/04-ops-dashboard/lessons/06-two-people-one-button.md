# Lesson 4.6: Two people, one button

*Reading: 10 minutes. You need: lesson 4.5, and lesson 3.4.*

10:00, Arjun opens order 106008. *Paid.* The telephone rings. 10:01, Sofia cancels the order, the customer has changed their mind. 10:02, Arjun hangs up and presses *Start picking*.

What should he see?

![Somebody else was faster](../images/screen-conflict.jpg)

Three things happen here, and all three matter:

1. The server says **no** (409, `order_changed`), because Arjun's browser sent the version that he had seen.
2. The page says **what happened**, in a sentence.
3. The page shows **the new facts**: cancelled, a refund on its way, by whom and when. And the button is gone.

Many programs do only the first. Then Arjun sees "Error 409", presses again, and again, and calls you.

## A change is called a mutation

Reading was `useQuery`. Changing is `useMutation`:

```tsx
const move = useMutation({
  mutationFn: (to: Status) => api.move(order.data!, to),        // sends the version too
  onSuccess: (fresh) => client.setQueryData(["order", id], fresh),
  onError: (error) =>
    error instanceof Problem && error.code === "order_changed" && order.refetch(),
  onSettled: () => {                                             // good or bad: the lists are old
    void client.invalidateQueries({ queryKey: ["orders"] });
    void client.invalidateQueries({ queryKey: ["kpis"] });
  },
});
```

We look at the **code** `order_changed`, never at the text. Texts change.

## The server tells you which buttons exist

How does the page know that a paid order can be picked, but not shipped? You could write the table from lesson 3.2 again in TypeScript. Then you have the rules twice, and in three months they are different.

Instead, every order brings its list:

```json
{"id": 106010, "status": "paid", "allowed_moves": ["picking"], ...}
```

```tsx
{o.allowed_moves.map((to) => (
  <button key={to} disabled={move.isPending} onClick={() => move.mutate(to)}>
    {VERBS[to] ?? to}
  </button>
))}
```

For Arjun the list is `["picking"]`, for Sofia `["cancelled"]`, for Priya both. If the rule changes, nobody touches the dashboard. **Rules live in one place.**

## Show it at once, or wait?

Some programs show the new state before the server has answered. This is called an *optimistic update*. It feels fast. A "like" under a photo may do that. If it goes wrong, nobody is hurt.

For orders and money we wait the 100 milliseconds. The button is grey as long as the request runs. If we showed "shipped" and took it back a second later, Arjun would never trust the page again.

## Forms that do not hurt

On the stock page Arjun corrects a number after counting. Small things decide if people like you:

- Ask for what the person **knows**. He has counted 37. So the box asks "How many are there?", and the program calculates the difference.
- Ask for the reason, and offer the three usual ones.
- Show the mistake **next to the box**, while the other boxes keep their text. A form that empties itself after a mistake is a punishment.
- The Enter key works. He types 200 numbers a day.

## Try it

Open two browser windows, one of them private. Sign in as `arjun` and as `sofia`, and open the same paid order. Sofia cancels. Be quick as Arjun, or set his window to *Offline* first (F12, Network), because the live update is faster than you.

## What goes wrong

- **"Are you sure?" for everything.** After one day everybody presses *Yes* without reading. Keep it for things that cannot be undone. Better: make them undoable.
- **The button works twice.** A fast double click sends two requests. Grey it out while the first one runs. And you know from Module 3 that the server protects itself anyway.
- **"Reload the page."** The program can do that by itself.

## Remember

- Send the version that the person saw. Then explain what has changed.
- The server says which buttons exist.
- For money: wait for the real answer.

## Check yourself

**1. Why does the page not contain the table of allowed moves?**

<details>
<summary>Answer</summary>

The rules would exist twice and drift apart. The server sends the allowed moves for this order and this person.

</details>

**2. When is an optimistic update a good idea?**

<details>
<summary>Answer</summary>

When it nearly always works and a mistake hurts nobody: a star, a like, a sorted list. Not for orders, payments or stock.

</details>

**3. A 409 comes back. What must the page do, besides showing a message?**

<details>
<summary>Answer</summary>

Load the order again and show the new facts, with the buttons that are possible now. Then the person can decide again.

</details>

Next: [Lesson 4.7, A screen for everybody](07-a-screen-for-everybody.md)
