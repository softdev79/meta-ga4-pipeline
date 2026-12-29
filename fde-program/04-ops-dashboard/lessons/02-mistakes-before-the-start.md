# Lesson 4.2: Mistakes before the start

*Reading: 11 minutes. You need: lesson 4.1. If you have never seen JavaScript: read slowly, and type every example.*

A browser understands one programming language, **JavaScript**. It is friendly. Too friendly:

```js
order.total_paisa / 100     // NaN
```

The field is called `total_paise`. JavaScript does not complain. It gives `NaN`, "not a number", and Arjun sees `₹NaN` in the table. On Monday. From a customer.

**TypeScript** is JavaScript plus types, and a checker that reads your code **before** it runs. The browser never sees the types. They are removed when the program is built.

## Python with other clothes

You already know most of it:

| Python | TypeScript |
|---|---|
| `price = 5` | `const price = 5;` (never changes) or `let price = 5;` |
| `def ago(iso: str) -> str:` | `function ago(iso: string): string { ... }` |
| `lambda x: x * 2` | `(x) => x * 2` |
| `f"Order {id}"` | `` `Order ${id}` `` |
| `None` | `null` (and `undefined`: "nobody ever put something here") |
| `[o["id"] for o in orders]` | `orders.map((o) => o.id)` |
| `a == b` | `a === b` (three signs, always) |

## The shape of an order

In `types.ts` we write down what the backend sends:

```ts
export const STATUSES = ["placed", "paid", "picking", "packed", "shipped",
                         "delivered", "cancelled", "returned"] as const;
export type Status = (typeof STATUSES)[number];

export interface OrderSummary {
  id: number;
  status: Status;            // not any text: only these eight words
  total_paise: number;
  ...
}
```

`Status` is not `string`. It is one of eight words. Write `"shiped"` somewhere, and the checker shows you the line.

Now we rename one field in this file, as it happens in real life when the backend changes, and ask the checker:

```bash
npm run typecheck
```

```text
src/components/OrderDrawer.tsx(68,105): error TS2551: Property 'total_paise' does not exist on type 'Order'. Did you mean 'total_paisa'?
src/pages/Orders.tsx(78,55): error TS2551: Property 'total_paise' does not exist on type 'OrderSummary'. Did you mean 'total_paisa'?
src/test/helpers.tsx(38,94): error TS2561: ...
```

Three places, in half a second, without starting anything. Without the types you would find the first one by clicking, and the second one through a customer.

## What the checker cannot do

It believes you. When the answer of the server arrives, we say "this is an `Order`", and nobody checks that. If the backend sends something else, the types are wrong and silent.

So `types.ts` here and `schemas.py` in Module 3 are **a contract in two languages**. Whoever changes one must change the other. In bigger projects a tool writes `types.ts` out of the `/openapi.json` of FastAPI.

## The word that switches everything off

```ts
const order: any = ...
```

`any` means: do not check this. One `any` spreads like water, because everything that you calculate with it is `any` too. If you really do not know what comes, write `unknown`. Then the checker forces you to look first.

Our settings in `tsconfig.json` are strict. The most useful one is `noUncheckedIndexedAccess`: `orders[0]` may be empty, so you have to think about the empty list.

## From paise to rupees

The backend counts in paise. When does it become `₹1,299.00`? As late as possible, at the moment of showing:

```ts
const rupees = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR" });
export const money = (paise: number) => rupees.format(paise / 100);
```

`Intl` is built into every browser and knows the Indian way: `₹1,29,900.00`, and `2.8L` for 2.8 lakh. Never build that by hand.

## Try it

Rename `city` to `town` in `types.ts` and run `npm run typecheck`. How many places? Put it back. Then try to give an order the status `"lost"` in `src/test/helpers.tsx`.

## What goes wrong

- **`as Order` to make the red line go away.** You have told the checker to be quiet, not repaired anything.
- **Two equals signs.** `0 == ""` is true in JavaScript. Always `===`.
- **Type checking only on your computer.** Our `npm run build` runs it first. A program with a type error cannot be published.

## Remember

- TypeScript finds the wrong name before a customer does.
- Closed lists of words instead of `string`.
- It trusts what you say about the server. Keep both sides of the contract together.

## Check yourself

**1. What does the browser do with the types?**

<details>
<summary>Answer</summary>

Nothing. They are removed when the program is built. They only help before it runs.

</details>

**2. The backend adds a new status `on_hold`. What does your dashboard do, and what do you change first?**

<details>
<summary>Answer</summary>

It shows the word, because the text comes from the server, but filters and colours do not know it. Add it to `STATUSES` first. Then the checker leads you to many of the places that need work.

</details>

**3. Why is `unknown` better than `any`?**

<details>
<summary>Answer</summary>

Both mean "I do not know what this is". With `any` you may do everything with it, also nonsense. With `unknown` you have to check first.

</details>

Next: [Lesson 4.3, A page is a function](03-a-page-is-a-function.md)
