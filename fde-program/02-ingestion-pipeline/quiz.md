# Quiz: Module 2

*20 questions, about 20 minutes. Answer first, then open the solution. 16 right answers are a good result. Below 12, read the lessons again that are named in the answers.*

## The job

**1.** A nightly script stops at a bad row, writes an error into a window that nobody sees, and yesterday's file stays in its place. How many problems are that?

- a) One, the bad row
- b) Two
- c) Three

<details>
<summary>Answer</summary>

**c.** One bad row stops everything, nobody is told, and old data looks like new data. (Lesson 2.1)

</details>

**2.** Priya wants the list "in real time". What is your first question?

<details>
<summary>Answer</summary>

"Which decision do you make with it, and when?" Take the slowest way that solves the problem. (Lesson 2.1)

</details>

**3.** Where does the password of the database belong?

- a) Into `config.py`, with a comment
- b) Into an environment variable or a secret store
- c) Into a private repository

<details>
<summary>Answer</summary>

**b.** The code is copied to many places, and Git forgets nothing. (Lesson 2.2)

</details>

**4.** Your program parked three records and finished. Which exit code?

<details>
<summary>Answer</summary>

0. Parking is normal work. Another number is for "a person must look at this". (Lesson 2.2)

</details>

## Reading

**5.** What does `yield` do?

- a) It ends the function and gives a value back
- b) It gives a value back and pauses the function there
- c) It starts the function a second time

<details>
<summary>Answer</summary>

**b.** The function goes on at the same place when the next value is wanted. (Lesson 2.3)

</details>

**6.** Why does page 999 with `OFFSET` take longer than page 1?

<details>
<summary>Answer</summary>

The database reads all skipped rows and throws them away. (Lesson 2.3)

</details>

**7.** `OFFSET` has a second problem, and it is not about speed. Which one?

<details>
<summary>Answer</summary>

When rows appear or disappear while you read, the pages move. Some rows you read twice, others never, without an error. (Lesson 2.3)

</details>

**8.** For 500 orders your program sends 501 queries. What is the name of this problem, and what do you do?

<details>
<summary>Answer</summary>

N+1 queries. Ask once for the lines of all 500 orders (`WHERE ORD_NO IN (...)`) and sort them in Python. (Lesson 2.3)

</details>

## Checking

**9.** Why is `4.35 * 100` not 435 in Python?

- a) A bug in Python
- b) A `float` cannot store 4.35 exactly
- c) Rounding is switched off

<details>
<summary>Answer</summary>

**b.** Store money as a whole number of paise, and calculate with `Decimal`. (Lesson 2.4)

</details>

**10.** The state of an order is `HOLD`, and your list does not know it. What is the best reaction?

- a) Use `placed` as a default
- b) Park the order and name the unknown value
- c) Skip the order

<details>
<summary>Answer</summary>

**b.** Then a person decides what it means. (Lessons 2.4 and 2.5)

</details>

**11.** An order has two mistakes. Why do you report both at once?

<details>
<summary>Answer</summary>

Otherwise it comes back after the first repair, and the people who help you lose their patience. (Lesson 2.4)

</details>

**12.** Usually 2% of the records are bad. Tonight it is 40%. What should the program do?

<details>
<summary>Answer</summary>

Stop and call a person. So many bad records are not typing mistakes but a change that nobody told you about. (Lesson 2.5)

</details>

**13.** You repaired a rule. The next run says "Nothing new since the last run". Why, and what now?

<details>
<summary>Answer</summary>

The bookmark has passed the parked rows, and they were not changed in the old system. Check the parked records again: `replay`. (Lesson 2.5)

</details>

## Surviving

**14.** What does *idempotent* mean?

<details>
<summary>Answer</summary>

Doing it twice gives the same result as doing it once. (Lesson 2.6)

</details>

**15.** The program saves the bookmark first and the data after it, in two transactions. The power fails in between. What happens?

- a) The batch is loaded twice
- b) The batch is lost, and nobody notices
- c) The database is damaged

<details>
<summary>Answer</summary>

**b.** That is the worst case. Save both in one transaction. (Lesson 2.6)

</details>

**16.** Which of these errors is worth a second try? A wrong password, a cut connection, 31 February, a server that says "busy".

<details>
<summary>Answer</summary>

The cut connection and the busy server. They can heal by themselves. (Lesson 2.7)

</details>

**17.** Why does the program wait a **random** time before it tries again?

<details>
<summary>Answer</summary>

So that many programs do not come back in the same moment and knock the server over again. (Lesson 2.7)

</details>

## Proving

**18.** A colleague repairs a mistake. All tests are green, before and after. What is missing?

<details>
<summary>Answer</summary>

A test that was red before the repair. No test knows this mistake, so it can come back. (Lesson 2.8)

</details>

**19.** Why is the manifest sent after the data file?

<details>
<summary>Answer</summary>

Its arrival means "everything is there". If it came first, the receiver would count a file that is still on its way. (Lesson 2.9)

</details>

**20.** The machine with the night job was off for the whole weekend. No error, no message. What would have helped?

- a) Better error messages
- b) More retries
- c) Somebody from outside who asks every morning "Is the file of today here?"

<details>
<summary>Answer</summary>

**c.** A program that does not run cannot say anything. (Lesson 2.9)

</details>
