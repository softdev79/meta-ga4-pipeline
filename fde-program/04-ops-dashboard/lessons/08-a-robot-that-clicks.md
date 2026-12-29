# Lesson 4.8: A robot that clicks

*Reading: 10 minutes. You need: lesson 4.7, and lesson 2.8.*

After every change you click through the page: sign in, open the list, choose a filter, move an order. The first time it takes three minutes. The twentieth time you skip it. That is the day when it breaks.

## Test like a person, not like a programmer

A bad test looks inside: "Is the state `isOpen` true?" If you build the page differently tomorrow, the test is red although everything works.

A good test does what Arjun does:

```tsx
test("moving an order sends the version we were looking at", async () => {
  location.hash = "#orders?open=101";
  const calls = fakeBackend({ "/api/orders/101": () => order(101), ... });
  show(<OrdersInApp />);

  await userEvent.click(await screen.findByRole("button", { name: "Start picking" }));
  await screen.findByRole("button", { name: "Mark as packed" });

  expect(calls.find((c) => c.path.endsWith("/status"))!.body)
    .toEqual({ to: "picking", expected_version: 2, note: null });
});
```

*Find the button that is called "Start picking" and press it.* `findByRole` finds what a screen reader finds too. If your test cannot find the button, a blind person cannot either. So you test two things at once.

The backend is a stand-in, like `FakeSource` in Module 2. That is how you can test things that are rare in real life:

```tsx
test("when someone else was faster, we say so and show the new facts", ...)
test("reconnects after a break and asks only for what it missed", ...)
```

## Time in a test

Reconnecting waits a second, then two, then four. Nobody wants to wait in a test. So we use a pretend clock:

```tsx
vi.useFakeTimers();
act(() => vi.advanceTimersByTime(1100));       // 1.1 seconds later, in no time
```

```bash
npm test
```

```text
 Test Files  4 passed (4)
      Tests  16 passed (16)
   Duration  1.75s
```

## And one real browser

These tests run in *jsdom*, a pretend browser. It does not draw anything and knows only a part of what a real one can. You remember the white page from lesson 4.3: 16 green tests, and in the real Chrome nothing worked.

So there is one more, slow and precious. **Playwright** starts a real browser, without a window, and talks to the **real** backend:

```js
await page.getByLabel("Username").fill("arjun");
await page.getByRole("button", { name: "Sign in" }).click();
...
await page.getByRole("button", { name: "Start picking" }).click();
await page.getByText(`Order ${id} is now picking`).first().waitFor({ timeout: 5000 });
```

```text
PASS  order 106010 moved to picking and the live feed showed it
```

In one line it proves: login, list, change, database, event, WebSocket, screen. And it fails for **every** error in the console of the browser, also when the page looks fine.

One such test for the most important way through the system is enough. Fifty of them are slow, break for small reasons, and in the end nobody looks.

## Never sleep in a test

```js
await page.waitForTimeout(3000);       // bad: hope
await page.getByText("Live").waitFor();   // good: wait for something
```

The first one is too short on a slow day and too long on all others.

## Try it

```bash
npm install --no-save playwright && npx playwright install chromium
node e2e/smoke.mjs http://localhost:5173 pictures
```

Both servers must be running. In the folder `pictures` you find photos of every step. Then break something: rename the button "Start picking". Which tests complain?

## What goes wrong

- **Tests for the colour of a button.** Then every small change costs an hour.
- **A test that is sometimes red.** Nearly always it is waiting for time and not for a thing.
- **Only the pretend browser.** It cannot know what the next Chrome will do.

## Remember

- Test what a person sees and does.
- The stand-in backend makes rare things easy: conflicts, broken lines.
- One way through everything in a real browser.

## Check yourself

**1. Why does the test look for a button by its name and not by a CSS class?**

<details>
<summary>Answer</summary>

People see the name, not the class. The test stays green when the look changes, and it is red when a person could not find the button.

</details>

**2. 16 tests are green and the page is white in Chrome. How is that possible?**

<details>
<summary>Answer</summary>

The tests run in a pretend browser that behaves differently in some details. You need at least one test in a real browser.

</details>

**3. What is wrong with `waitForTimeout(3000)`?**

<details>
<summary>Answer</summary>

It hopes that three seconds are enough. On a slow machine they are not, on a fast one you lose time. Wait for the thing itself.

</details>

Next: [Lesson 4.9, Out into the world](09-out-into-the-world.md)
