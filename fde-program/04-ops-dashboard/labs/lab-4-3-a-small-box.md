# Lab 4.3: A small box, done properly

| | |
|---|---|
| **Time** | 2 hours |
| **Cost** | Nothing |
| **AWS services** | None |
| **You need** | Lab 4.2, lessons 4.6 to 4.8 |
| **You learn** | To build one feature from the wish to the test, and to check it without a mouse |

Arjun gets a telephone call: "What about order 106001?" He opens the list and scrolls. He wants a box: type the number, press Enter, see the order.

One small box. We do it as if it were a big one.

## Step 1: Ask before you build

What can go wrong with a box for a number? Write five cases before you read on.

<details>
<summary>What we found</summary>

- He copies "Order 106001" out of an e-mail, with the word.
- He copies it with spaces: `106 001`.
- The box is empty and he presses Enter.
- The number does not exist.
- He wants to go back to his list afterwards, with the same filter as before.

</details>

## Step 2: The test first

At the end of `src/test/orders.test.tsx`:

```tsx
test("typing a number opens that order, also with spaces in it", async () => {
  location.hash = "#orders";
  fakeBackend({
    "/api/orders": () => ({ items: [], next_cursor: null }),
    "/api/orders/101": () => order(101),
  });
  show(<OrdersInApp />);
  await userEvent.type(screen.getByLabelText("Order number"), "Order 1 01{Enter}");
  await screen.findByRole("dialog", { name: "Order 101" });
  expect(location.hash).toBe("#orders?open=101");
});

test("an empty box explains itself", async () => {
  location.hash = "#orders";
  fakeBackend({ "/api/orders": () => ({ items: [], next_cursor: null }) });
  show(<OrdersInApp />);
  await userEvent.type(screen.getByLabelText("Order number"), "{Enter}");
  expect(screen.getByRole("alert").textContent).toBe("Please type an order number.");
});
```

```bash
npm test
```

Two are red: `Unable to find a label with the text of: Order number`. Good. A test that was never red proves nothing.

## Step 3: The component

At the end of `src/pages/Orders.tsx`:

```tsx
function JumpTo({ onGo }: { onGo: (id: string) => void }) {
  const [text, setText] = useState("");
  const [hint, setHint] = useState("");

  const submit = (event: React.FormEvent) => {
    event.preventDefault();                  // without this the browser reloads the whole page
    const id = text.replace(/\D/g, "");      // "Order 106 001" becomes "106001"
    if (!id) return setHint("Please type an order number.");
    setHint("");
    setText("");
    onGo(id);
  };

  return (
    <form onSubmit={submit}>
      <label>
        Order number
        <input value={text} onChange={(event) => setText(event.target.value)} inputMode="numeric" size={10} />
      </label>
      {hint && <p role="alert">{hint}</p>}
    </form>
  );
}
```

`\D` means "everything that is not a digit". Because it is a real `<form>`, the Enter key works without a line from us.

Now use it, inside the `filters` box, after the `</label>` of the warehouse:

```tsx
<JumpTo onGo={(id) => go({ open: id })} />
```

`go` only changes the address. The page already knows what to do with `open=101`. You wrote no line for opening the order. That is the reward for keeping things in the address.

```bash
npm run typecheck && npm test
```

```text
 Test Files  4 passed (4)
      Tests  18 passed (18)
```

## Step 4: The number that does not exist

Type `999999` in the real page. The window opens and says that there is no such order. Is that a good answer for Arjun? What would you say to him? Perhaps: "No order 999999. Is a digit missing?" Decide, build it, and write the test for it.

## Step 5: Without a mouse

Put the mouse away and do Arjun's work:

1. Tab to the box, type the number, Enter.
2. Tab to *Start picking*, Enter.
3. Escape. Where are you now? Can you type the next number at once?

Then *Rendering → Emulate vision deficiencies* and zoom to 200%. Does the box still stand where it should?

![The page with green blindness](../images/screen-colourblind.jpg)

## Step 6: In a real browser

```bash
npm install --no-save playwright && npx playwright install chromium     # once
node e2e/smoke.mjs http://localhost:5173 pictures
```

```text
PASS  order 106010 moved to picking and the live feed showed it
```

Add two lines to `e2e/smoke.mjs` that use your box with a real order number.

## Step 7: Show it

Commit it with a message that says **why**, not what:

```bash
git add src e2e && git commit -m "Orders: jump to an order by number, for calls from customers"
```

## You are finished when

- [ ] 18 tests or more are green, and you have seen yours red
- [ ] you have decided what Arjun reads for a number that does not exist
- [ ] the whole way works without a mouse
- [ ] the test in the real browser uses your box

## If something does not work

| What you see | What to do |
|---|---|
| The page reloads when you press Enter | `event.preventDefault()` is missing |
| `Found multiple elements with the role "alert"` | Two messages at once. Search inside of the form: `within(...)` |
| `Cannot find module 'playwright'` | Run step 6 in the folder `project/` |
| Playwright on Linux: missing libraries | `npx playwright install --with-deps chromium` |

## Clean up

Delete the folder `pictures`. Keep your box. You will need it in Module 5.

Next: [Lab 4.4, An address for Bhiwandi](lab-4-4-an-address.md)
