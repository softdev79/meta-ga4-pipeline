# Lab 4.1: Make it yours

| | |
|---|---|
| **Time** | 90 minutes |
| **Cost** | Nothing. Everything runs on your computer |
| **AWS services** | None |
| **You need** | Node.js 22 or newer ([toolchain](../../00-start-here/01-toolchain.md)), the backend from Module 3, lessons 4.1 to 4.3 |
| **You learn** | To start a React project, find your way in it, and change it without fear |

## Step 1: Start both halves

Window 1, the backend:

```bash
cd fde-program/03-platform-backend/project
. .venv/bin/activate
python -m app.seed            # only the first time
uvicorn app.main:app
```

Window 2, the dashboard:

```bash
cd fde-program/04-ops-dashboard/project
npm install                   # about a minute, only the first time
npm run dev
```

```text
  VITE v8.4.6  ready in 214 ms
  ➜  Local:   http://localhost:5173/
```

Open the address. Sign in as `arjun`, password `meridian-demo`. You should see this, with other numbers:

![The first page](../images/screen-overview.jpg)

Is it quiet? Then bring life into it, in window 3 (again with the environment of the backend):

```bash
python -m app.simulate --rate 2 --seconds 300
```

## Step 2: Find your way

Answer with the editor, not by guessing:

1. Which file draws the orange box "Late orders"?
2. Click on "Late orders". Look at the address in the browser. Which function reads it?
3. Where is written that a paid order gets the button *Start picking*? (Careful. Two places play a role.)
4. Sign out, and sign in as `sofia`. Open a paid order. Which button is there now?

## Step 3: A sixth box

Arjun: "I want to see how many are **in packing** right now." The number is already on its way, in `by_status`. In `src/pages/Overview.tsx`, below the box *Late orders*:

```tsx
<Tile label="In packing" value={(k.by_status.picking ?? 0).toLocaleString("en-IN")} href="#orders?status=picking" />
```

Save the file and look at the browser. The page changes without a reload. That is Vite.

Why `?? 0`? Remove it and ask the checker:

```bash
npm run typecheck
```

It complains that the value is possibly `undefined`. On a day when no order is in picking, the backend does not send that word at all. The checker has thought of a morning that you did not think of. Put it back.

## Step 4: Break the contract

Rename `total_paise` to `total_paisa` in `src/types.ts`, in the interface `OrderSummary`. **Before you run the checker**, look at the browser. What does it show? Nothing has changed, because types do not exist in the browser. Now:

```bash
npm run typecheck
```

```text
src/components/OrderDrawer.tsx(68,105): error TS2551: Property 'total_paise' does not exist on type 'Order'. Did you mean 'total_paisa'?
src/pages/Orders.tsx(78,55): error TS2551: Property 'total_paise' does not exist on type 'OrderSummary'. Did you mean 'total_paisa'?
src/test/helpers.tsx(38,94): error TS2561: ...
```

Put it back, and check that it is quiet again.

## Step 5: Five seconds

Show the page to somebody for five seconds. Close it. Ask: "What is wrong in the warehouse today?" Write the answer down word for word. Then decide if your sixth box helps or only makes noise. Taking it out again is a good result too.

## You are finished when

- [ ] the dashboard says **Live** and the feed moves
- [ ] you can answer the four questions with file names
- [ ] your box is a door to the right list
- [ ] you have seen the checker find a mistake that the browser did not show

## If something does not work

| What you see | What to do |
|---|---|
| "The server cannot be reached" at the login | The backend is not running, or on another port. Open `http://localhost:8000/docs` |
| "Wrong username or password" | Run `python -m app.seed` once. The password is `meridian-demo` |
| `EBADENGINE` or a strange error from Vite | `node --version` must be 22 or newer |
| The page is white | F12, tab *Console*. The first red line is the important one |
| "Reconnecting" all the time | The backend was started in another folder and has another key. Sign out and in |

**Answers to step 2.** 1: `pages/Overview.tsx`. 2: `useRoute` in `App.tsx`. 3: the word stands in `VERBS` in `OrderDrawer.tsx`, but **if** the button exists is decided by the backend with `allowed_moves`. 4: *Cancel order*.

## Clean up

Ctrl+C in all windows. `git diff` shows your changes. Keep them, or go back with `git checkout src`.

Next: [Lab 4.2, When the line breaks](lab-4-2-when-the-line-breaks.md)
