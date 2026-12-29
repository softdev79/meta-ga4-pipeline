# Project 4: The screen on the wall

*Time: 16 to 20 hours. Cost: 0, or a few hours of a small server for the last step. Do the labs first.*

Arjun writes: "The people in Bhiwandi have seen my dashboard. Now they want one too. There is a big old TV on the wall of the packing hall. Imran says that he will not touch a mouse with his gloves on. Can you do that by Friday?"

It sounds like your page, only bigger. It is not. The person stands six metres away, has no mouse, works in noise, and looks up for two seconds.

## What you hand in

```text
meridian-dashboard/
  README.md                    how to start it, and one picture
  src/pages/Wall.tsx           the new page, at #wall?warehouse=BHI
  src/test/wall.test.tsx
  docs/screen-brief.md         from the template
  docs/accessibility.md        from the template, with what you found
  docs/hall-test.md            photo or notes of your six-metre test
```

Start with our code in this folder. The page itself is yours.

## The steps

**1. Ask before you draw.** Write at least eight questions to Imran and Arjun first. Then open the answers.

<details>
<summary>What Imran and Arjun say</summary>

- *What do you want to know when you look up?* "How many are waiting for me, and if one is burning." Burning means: paid more than 24 hours ago and not yet shipped.
- *What do you do then?* "I shout the number to Asif, and he packs it first." So the **order number** must be readable, not only a count.
- *How many of them?* "The three oldest. More I can't remember anyway."
- *Do you want sound?* "Please no."
- *Red and green?* Imran: "Forget the colours."
- *Who switches the TV on?* Nobody. It is always on, also at night. It restarts by itself after a power cut and opens the last address.
- *Names of customers?* Arjun: "No! Drivers from other companies walk through the hall."
- *And who signs in?* Silence. Then: "Good question." (See step 4.)

</details>

**2. The screen brief.** Fill in [the template](../templates/screen-brief.md). There is a [finished example](../templates/examples/screen-brief-overview.md). What do you deliberately leave out?

**3. Build it.** These things must work:

- It shows **one** warehouse, chosen in the address: `#wall?warehouse=BHI`.
- Orders waiting for picking and for packing, as two very large numbers.
- The three oldest late orders, with number and age.
- A clock, and the word **Live** or a clear warning that the picture is old: "No connection since 14:05". On a wall an old picture is worse than on a desk, because nobody presses F5.
- When there is nothing late, say so in a friendly way.
- No menu, no buttons, no scrolling at 1920 × 1080 and at 1280 × 720.
- It runs for a week. What grows, if nobody ever reloads the page?

**4. The login that nobody does.** The token ends after eight hours. At night the wall shows the login page, and in the morning nobody has the password. Think of three ways to solve this. For each one, write what a thief can do who takes the TV, or its address. Choose one and give your reason in the README. Building it is not required. (One hint: a role `wall` that may only read these few numbers changes a lot.)

**5. Tests.** At least: the right warehouse is asked for. The oldest order stands at the top. The empty hall. The warning about the lost connection, with a pretend clock.

**6. The hall test.** Put your laptop at one end of a corridor, or make the page very small (at a distance of 60 cm, a tenth of the size is like six metres). Can somebody else read the number of the oldest order in two seconds? Test with *Emulate vision deficiencies* too. Write down what you had to change.

**7. Publish it**, as in lab 4.4, and open it on a real TV or an old telephone. Delete everything afterwards.

**8. Show it to "Imran".** Ask somebody to play him. Give them [the answers](#the-steps) from step 1. Three minutes, no technical words.

## How your work is judged

0 = missing, 1 = there, 2 = good. **12 of 16** is a good result, **14** is ready for an interview.

| Criterion | 2 points means |
|---|---|
| The brief | One real person, one decision, and a list of what is left out |
| Two seconds | A stranger reads the oldest order from six metres |
| Not colour alone | Everything can be read without any colour |
| Honest | A broken line is clearly visible, with the time |
| Private | No names of customers, no more rights than needed, and a thought-out answer to step 4 |
| Lasting | It runs for days. Lists have limits, timers are cleaned up |
| Tests | They describe what people see, and one of them moves the clock |
| Code | Typed without `any`, uses what is already there instead of copying it |

## If you want more

- Ask the backend for a new, small endpoint `/api/ops/wall?warehouse=BHI`. Compare: how many bytes does the page load before and after?
- Hindi and Marathi. `Intl` helps with numbers and dates. Who checks the words?
- Bhiwandi loses its connection for an hour every week. What could the page still do?

## What is in this folder

| | |
|---|---|
| `src/App.tsx` | Frame, menu, login, and which page is shown |
| `src/api.ts` | The only place that talks to the backend |
| `src/live.ts` | The WebSocket: coming back, catching up, refreshing calmly |
| `src/types.ts` | The contract with `schemas.py` of Module 3 |
| `src/pages/`, `src/components/` | What people see. *Copilot* and *Approvals* wake up in Modules 5 and 6 |
| `src/test/` | 16 tests with a pretend backend |
| `e2e/smoke.mjs` | One way through everything, in a real browser |
| `aws/` | Website in S3 and CloudFront |

```bash
npm install
npm run dev          # http://localhost:5173, needs the backend of Module 3 on port 8000
npm run typecheck
npm test
npm run build        # writes dist/
```

Next: [the quiz](../quiz.md), then [Module 5](../../05-production-rag/README.md).
