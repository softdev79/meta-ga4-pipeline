# Quiz: Module 4

Twenty questions. Answer aloud or on paper before you open the answer. With 15 right answers you are ready to go on.

## People and screens

**1. You have two hours with Arjun before you build the first page. What do you do with them?**

<details>
<summary>Answer</summary>

Sit next to him and watch him work, mostly silent. Write down what he looks at, whom he calls, and what he copies by hand. (Lesson 4.1)

</details>

**2. Name the four states of every part of a page.**

<details>
<summary>Answer</summary>

Data, loading, nothing there, error. (Lesson 4.1)

</details>

**3. A page has twelve red numbers. What is the problem?**

<details>
<summary>Answer</summary>

When everything shouts, nobody is heard. Only what needs a decision now should stand out. (Lesson 4.1)

</details>

**4. Why is colour alone not enough to show that an order is late?**

<details>
<summary>Answer</summary>

About one man in twelve cannot tell some colours apart, and screens in bright halls show them badly. A word or a form must say the same. (Lesson 4.7)

</details>

**5. What do you get for free when you use `<button>` instead of `<div onClick>`?**

<details>
<summary>Answer</summary>

It can be reached with Tab, works with Enter and Space, and a screen reader says that it is a button. (Lesson 4.7)

</details>

## TypeScript and React

**6. When does TypeScript find a wrong field name, and when does it not?**

<details>
<summary>Answer</summary>

It finds it before the program runs, wherever your code uses a name that is not in the type. It does not find it when the server sends something else than you have written down, because at run time the types are gone. (Lesson 4.2)

</details>

**7. What does `any` do, and why does it spread?**

<details>
<summary>Answer</summary>

It switches the checker off for this value. Everything that is calculated from it is `any` too. (Lesson 4.2)

</details>

**8. What is wrong here? `const [late, setLate] = useState(orders.filter(isLate).length)`**

<details>
<summary>Answer</summary>

It is a copy of something that can be calculated. When `orders` changes, `late` stays old. Calculate it while drawing. (Lesson 4.3)

</details>

**9. Why do the filters stand in the address of the page?**

<details>
<summary>Answer</summary>

Reload, back button and shared links work without extra code. (Lesson 4.3)

</details>

**10. `useEffect(() => box.current?.scrollIntoView())` made the whole page white one day. Why?**

<details>
<summary>Answer</summary>

The short arrow function returns the result of the call. A new browser returned an object, and React tried to call it as the cleaning function. With `{ }` around the body nothing is returned. (Lesson 4.3)

</details>

## Data and live updates

**11. What must be part of a `queryKey`?**

<details>
<summary>Answer</summary>

Everything the question depends on: filter, warehouse, page, number of the order. Otherwise answers to different questions get mixed up. (Lesson 4.4)

</details>

**12. Which errors are tried again automatically, and which not?**

<details>
<summary>Answer</summary>

No network and errors of the server (5xx): yes, a few times. Answers like 403, 404 or 409: no, they will not change by themselves. (Lesson 4.4)

</details>

**13. 100 events in one second. What happens at once, and what happens once?**

<details>
<summary>Answer</summary>

At once: the status word in the rows that are visible, and the feed. Once, after a second: the lists and numbers are loaded fresh. (Lesson 4.5)

</details>

**14. What does the browser send first after it has connected again, and why?**

<details>
<summary>Answer</summary>

Its token and the number of the last event it has seen. So the server can send exactly what is missing. (Lesson 4.5)

</details>

**15. The connection is broken. Why do we leave the old numbers on the screen?**

<details>
<summary>Answer</summary>

Numbers from a minute ago still help. But the page must say clearly that they are not live. (Lesson 4.5)

</details>

**16. Arjun presses a button on an order that Sofia has just changed. Describe what he should see.**

<details>
<summary>Answer</summary>

A sentence that somebody else has changed the order, the new state and history, and only the buttons that are possible now. (Lesson 4.6)

</details>

**17. Where does the page know from which buttons an order has?**

<details>
<summary>Answer</summary>

The server sends `allowed_moves`, for this order and this person. So the rules exist only once. (Lesson 4.6)

</details>

## Tests and publishing

**18. Why do we need a test in a real browser although 16 others are green?**

<details>
<summary>Answer</summary>

The others run in a pretend browser with a pretend backend. Only the real one shows if all parts fit together and what a new version of Chrome does. (Lesson 4.8)

</details>

**19. Which file must a browser ask for each time, and which may it keep for a year?**

<details>
<summary>Answer</summary>

`index.html` each time, because it names the current files. The files in `assets/` for a year, because their name changes with their content. (Lesson 4.9)

</details>

**20. Your colleague gets "blocked by CORS policy" and wants to allow `*`. Which better way do you know?**

<details>
<summary>Answer</summary>

Put the page and the API behind one common address, as we do with CloudFront and with Vite. Then the browser does not see a foreign address at all. (Lesson 4.9)

</details>

---

Under 15? Read the lessons that are named in your wrong answers, and try again tomorrow. Then go on with [Module 5](../05-production-rag/README.md).
