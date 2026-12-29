# Lesson 4.4: A copy that knows its age

*Reading: 11 minutes. You need: lesson 4.3.*

The truth about the orders lives in the database. What Arjun sees is a **copy**, and from the first second on it gets older. Most trouble in dashboards comes from forgetting this.

## Loading data has more traps than you think

The first version is always this:

```tsx
useEffect(() => { fetch("/api/orders").then((a) => a.json()).then(setOrders); }, []);
```

What is missing? The loading state. The error state. A second try when the Wi-Fi blinks. And a mean one: Arjun clicks *paid*, then quickly *packed*. Two questions are on the way. If the answer for *paid* comes last, he sees paid orders under the title *packed*.

You could write all that. Or you use a library that has already fallen into these holes: **TanStack Query**.

```tsx
const page = useQuery({
  queryKey: ["orders", { status, warehouse, cursor }],
  queryFn: () => api.orders({ status, warehouse, cursor }),
  placeholderData: keepPreviousData,
});
```

The `queryKey` is the **name of the copy**. Everything the question depends on belongs into it. Another filter is another name, so answers can never be mixed up. Two components that ask for the same name share one request.

Then you have the four states from lesson 4.1 for free:

```tsx
<ErrorNote error={page.error} />
{page.isPending && <Loading rows={12} />}
{page.data?.items.length === 0 && <Empty>No orders match these filters.</Empty>}
```

`keepPreviousData` keeps the old page on the screen, a little paler, until the new one is there. Nothing blinks.

## Trying again, but not for everything

You know the question from lesson 2.7: *can it heal by itself?*

```tsx
retry: (count, error) =>
  !(error instanceof Problem && error.status >= 400 && error.status < 500) && count < 3,
```

A blinking network: try again. "You may not" (403): asking three times does not help.

## When is a copy too old?

Three things make the copy fresh again:

1. **Time.** After five seconds a copy counts as *stale*. It is still shown, but when Arjun comes back to the window, a new one is loaded in the background.
2. **Our own action.** After "Mark as packed" we say: all lists of orders are old now.

```tsx
void client.invalidateQueries({ queryKey: ["orders"] });
```

3. **A message from the server.** Somebody else did something. That is the next lesson.

`invalidate` is a beautiful idea: you do not say what the new value is. You only say "this is no longer true", and the library asks the server. **One place knows the truth.**

## Errors in the words of people

All requests go through one function in `api.ts`. It turns every "no" of the backend into a `Problem` with the fixed `code` and the sentence. So every page can show it the same way.

Two cases need special care:

- **No answer at all.** "The server cannot be reached. Check your connection; we keep trying." Not `TypeError: Failed to fetch`.
- **401.** The token has ended. Back to the login page, and **throw away all copies**. The next person at this computer must not see the data of the last one.

## Try it

Open the tools of the browser (F12), tab *Network*, and choose *Slow 4G*. Click quickly through the filters. Then choose *Offline* and click again. Which sentence do you see? Go online. What happens without a click?

## What goes wrong

- **Something is missing in the `queryKey`.** The warehouse is not part of the name, so the page shows the list of Bengaluru under the title Bhiwandi.
- **The answer is copied into a `useState`.** Now you have a copy of a copy, and only one gets fresh.
- **"Something went wrong."** Alone, this sentence helps nobody. What can the person do now?

## Remember

- The screen shows a copy. The truth is on the server.
- Everything the question depends on goes into its name.
- After a change: say what is old, and ask again.

## Check yourself

**1. Arjun clicks *paid* and quickly *packed*. Why can the list never be wrong now?**

<details>
<summary>Answer</summary>

The two lists have different names. The late answer for *paid* goes into the copy with the name *paid*, and the page shows the copy named *packed*.

</details>

**2. After "Mark as packed", why do we not simply change the number on the overview ourselves?**

<details>
<summary>Answer</summary>

We would need to repeat the rules of the backend in the browser, and other people change things too. Marking it as old and asking again is simpler and always right.

</details>

**3. Why is a 403 not tried again?**

<details>
<summary>Answer</summary>

It cannot heal by itself. The answer will be the same, and the user waits longer for the message.

</details>

Next: [Lesson 4.5, Live, but calm](05-live-but-calm.md)
