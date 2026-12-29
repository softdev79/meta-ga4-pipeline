# The primer: two weeks from zero

*Ten days, 60 to 90 minutes each. You need: a computer, Python and Git ([installed](01-toolchain.md)). No knowledge at all.*

You have never written a program? Good. Then you have no bad habits.

In two weeks you will write a small program that reads the orders of a shop, finds the broken ones and makes a report. You will have tested it, and it will be on GitHub. That is all you need to begin with Module 1.

Two rules:

1. **Type everything yourself.** Do not copy. Your fingers learn, too
2. **Errors are normal.** Read the last line first. It nearly always says what is wrong. A professional sees twenty of them a day

![Ten days](images/primer.png)

---

## Day 1: The terminal

A terminal is a window in which you write instead of clicking. Open it (Ubuntu on Windows, *Terminal* on a Mac), and type each line, then Enter:

```bash
pwd                  # where am I?
mkdir -p ~/code/first       # make a folder. ~ means "my home"
cd ~/code/first      # go into it
echo "hello" > note.txt      # write a word into a file
ls                   # what is here?
cat note.txt         # show it
cp note.txt copy.txt # copy
mv copy.txt old.txt  # rename
ls
rm old.txt           # delete. There is no bin. Gone is gone
cd ..                # one folder up
```

What stands behind `#` is a comment for you. The computer ignores it.

Three keys that save hours: **Tab** completes a name. **Arrow up** brings back the last command. **Ctrl+C** stops a program that does not stop.

**Exercise.** Make a folder `~/code/day1` with two files in it, `a.txt` and `b.txt`. Rename `b.txt` into `c.txt`. Do it without the mouse.

## Day 2: Files with data

Go into the folder of this primer in your copy of the repository:

```bash
cd ~/code/YOUR-REPO/fde-program/00-start-here/primer
head -3 orders.csv
```

```text
order,customer,product,pieces,price,warehouse
1001,Farhan,"Tea cup, set of 6",1,599,Gurugram
1002,Hari,"Tea cup, set of 6",1,599,Bengaluru
```

A **CSV** is a table as text. The first line has the names, and commas separate the columns. If there is a comma inside a text, quotes stand around it.

```bash
wc -l orders.csv                 # count lines
grep Bhiwandi orders.csv         # show only lines with this word
grep Bhiwandi orders.csv | wc -l # both together. | hands the result on
```

```text
31 orders.csv
...
10
```

31 lines, but only 30 orders. Why? (The first line has the names.)

**Exercise.** How many orders are from Farhan? How many lunch boxes?

<details>
<summary>Answer</summary>

`grep Farhan orders.csv | wc -l` says 6, `grep -c "Lunch box" orders.csv` says 11.

</details>

## Day 3: Python, the first hour

```bash
python3
```

You are now inside Python. It answers at once. `>>>` is its question mark:

```python
>>> 2 * 1299
2598
>>> name = "Anita"
>>> pieces = 2
>>> price = 1299
>>> print(name, "pays", pieces * price, "rupees")
Anita pays 2598 rupees
>>> "2" + "2"
'22'
>>> int("2") + 2
4
```

`name`, `pieces` and `price` are **variables**: names for values. In quotes is text, without quotes is a number. `"2" + "2"` is `22`, because texts are glued together. Remember this, it will catch you at least once.

Leave with `exit()`. Now a real program. Write into a file `hello.py`:

```python
name = input("Who orders? ")
pieces = int(input("How many? "))
total = pieces * 1299
print(f"{name} pays {total} rupees")
```

```bash
python3 hello.py
```

The `f` before the quotes says: put the values in where the curly brackets are.

**Exercise.** What happens if you answer "two"? Read the last line of the error. What does it want to tell you?

## Day 4: Decide and repeat

```python
pieces = 12

if pieces <= 0:
    print("That is not possible")
elif pieces > 10:
    print("Please call us")
else:
    print("Thank you")
```

The four spaces at the beginning are not decoration. They say what belongs together. Many values together are a **list**, and `for` takes one after the other:

```python
prices = [1299, 899, 349]

total = 0
for price in prices:
    total = total + price
    print("so far", total)

print("altogether", total)
```

```text
so far 1299
so far 2198
so far 2547
altogether 2547
```

**Exercise.** Print only the prices above 500. Then count how many there are.

<details>
<summary>Answer</summary>

```python
many = 0
for price in prices:
    if price > 500:
        print(price)
        many = many + 1
print(many)
```

</details>

## Day 5: Things with names

A list has positions. A **dictionary** has names. It is the most useful thing in Python, and half of this program consists of them:

```python
order = {"number": 1003, "customer": "Bharat", "pieces": 1, "price": 1299}

print(order["customer"])
order["warehouse"] = "Bhiwandi"
print(order["pieces"] * order["price"])
print(order.get("phone", "no phone"))
```

```text
Bharat
1299
no phone
```

And a **function** is a recipe with a name. You write it once and use it often:

```python
def total(order):
    return order["pieces"] * order["price"]


orders = [
    {"customer": "Bharat", "pieces": 1, "price": 1299},
    {"customer": "Esha", "pieces": 2, "price": 899},
]
for order in orders:
    print(order["customer"], total(order))
```

```text
Bharat 1299
Esha 1798
```

**Exercise.** Write a function `is_big(order)` that returns `True` if the total is above 1,500. Who has a big order?

**Weekend.** Go for a walk. Honestly. The brain sorts everything while you do nothing.

## Day 6: Git, the memory of your work

Git takes photos of your folder. You can look at each of them again, and go back.

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"

mkdir -p ~/code/morning-report && cd ~/code/morning-report
git init
echo "# Morning report" > README.md
git add README.md                    # this belongs into the photo
git commit -m "First page"           # click
git log --oneline                    # the album
```

Now change the README, and look before you take the photo:

```bash
echo "Reads the orders and finds the broken ones." >> README.md
git diff                             # what is different? + is new
git add README.md && git commit -m "Say what it does"
```

Then bring it to GitHub: on [github.com/new](https://github.com/new) make an empty repository `morning-report`, and copy the lines that it shows you under *push an existing repository*.

> [!WARNING]
> Never put a password or a key into Git. Not even for a minute. The photo stays in the album even if you delete the file later.

**Exercise.** Copy `orders.csv` from the primer into this folder. Take a photo of it. Can you see it on GitHub?

## Day 7: How programs talk to each other

When you open a page, your browser sends a question to another computer, and it answers. The language is called **HTTP**. Let us play both sides.

In one terminal, in the folder of the primer:

```bash
python3 shop.py
```

In a second terminal:

```bash
curl -i http://127.0.0.1:8099/orders/1001
```

```text
HTTP/1.0 200 OK
Content-Type: application/json

{"customer": "Anita", "state": "packed"}
```

- `127.0.0.1` means "this computer". `8099` is the door number (**port**) at which the program is waiting
- **200** means: here you are. Try `/orders/77`. It says **404**: there is none
- The answer is **JSON**. Does it look like a dictionary? Exactly

From Python:

```python
import json
import urllib.request

with urllib.request.urlopen("http://127.0.0.1:8099/orders/1001") as answer:
    order = json.load(answer)
print(order["customer"], "is waiting for a parcel that is", order["state"])
```

```text
Anita is waiting for a parcel that is packed
```

That is an **API**: a web page for programs. In Module 3 you build a real one.

**Exercise.** Open `shop.py`. You do not have to understand everything. Add a third order, start it again, ask for it.

## Day 8: The morning report

Now your own program. In `~/code/morning-report`, write `report.py`. It should:

1. read `orders.csv`
2. put lines with a problem aside: pieces is not a whole number above zero, or the warehouse is missing
3. print how many are good, and which are not

This is how you read a CSV:

```python
import csv

with open("orders.csv", encoding="utf-8", newline="") as file:
    for row in csv.DictReader(file):
        print(row["order"], row["pieces"])
```

Every value from a file is **text**, also `"2"`. `"2".isdigit()` says whether it can become a number.

Do it in small steps, and run it after each one. Not everything at once! Begin with three functions: `problem(row)` returns a text or `None`, `read_orders(path)` returns two lists, `totals(orders)` returns rupees for each warehouse. If you are stuck for longer than 30 minutes, look into [the solution](primer/solution/report.py), close it, and write it yourself.

```text
27 good orders, 3 to look at
   Bengaluru   15,685 rupees
   Bhiwandi    12,236 rupees
   Gurugram    10,588 rupees
   order 1008: pieces is "two"
   order 1017: pieces is "-1"
   order 1023: no warehouse
```

Do you see what you have just done? You did not throw the broken lines away, and you did not hide them. You *showed* them. That is what a good engineer does, and Module 2 is about nothing else.

## Day 9: Prove it

How do you know that it is right? You could look at it each time. Better: a program that checks your program.

Each project gets its own small box for additional tools, a **virtual environment**:

```bash
cd ~/code/morning-report
python3 -m venv .venv
source .venv/bin/activate            # now (.venv) stands before your line
pip install pytest
cp ~/code/YOUR-REPO/fde-program/00-start-here/primer/test_report.py .
python -m pytest -q
```

```text
......                                                                   [100%]
6 passed in 0.01s
```

Some are red? Read the line with `E` at the beginning. It says what it expected and what came. Repair, run again.

Then break it on purpose: make `problem` always return `None`. Which tests notice it? A test that never turns red is worth nothing.

**Exercise.** Write a seventh test: an order with zero pieces has a problem.

## Day 10: Show it

Write `.venv/` into a file `.gitignore`, so that the box does not go to GitHub. Then the README. A stranger should be able to use it in one minute:

- What does it do, for whom? (one sentence)
- How do you start it?
- What does the result look like? (copy it in)

```bash
git add . && git status              # look first. Only what you want?
git commit -m "Report with tests"
git push
```

Then explain it to somebody who does not program. Two minutes: who has which problem, what does your program do?

**You are ready.** Not because you know everything. But because you have done the whole loop: a problem, a small thing, a test, a page that explains it. The next 17 months are the same loop, only bigger.

## Can you do it?

- [ ] I move around in the terminal without the mouse
- [ ] I can write a function with `if` and `for`
- [ ] I read the last line of an error first
- [ ] I take photos with Git, and they are on GitHub
- [ ] I know what 200, 404 and JSON are
- [ ] Six green tests, and I have seen them red

Four of six? Go on. The rest comes while working.

## If you want more

- *The* free book: [Automate the Boring Stuff with Python](https://automatetheboringstuff.com), chapters 1 to 6
- The official [Python tutorial](https://docs.python.org/3/tutorial/), chapters 3 to 5
- For Git: [Pro Git](https://git-scm.com/book), chapters 1 and 2

Next: [Your AWS account](03-aws-account.md), or straight to [Module 1](../01-fde-launchpad/README.md). You need AWS for the first time in week 5.
