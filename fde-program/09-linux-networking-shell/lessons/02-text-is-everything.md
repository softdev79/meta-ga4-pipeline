# Lesson 9.2: Text is everything

*Reading: 10 minutes. You need: lesson 9.1.*

"The shop was slow on Friday," says Priya. "Can you find out why?" There is no dashboard for that day. There is only a file with 24,385 lines:

```text
10.20.8.153 - - [26/Nov/2027:14:13:07 +0000] "GET /api/orders/4711 HTTP/1.1" 503 90 "-" "Mozilla/5.0" 0.434
```

In Excel you need a quarter of an hour. In the terminal it takes a minute, on any server in the world, without installing anything.

## Small tools, one pipe

Linux has a wonderful idea from 1973: **small programs that each do one thing, and a pipe that connects them.** The output of one is the input of the next. `|` is the pipe.

![Five small tools make one answer](../images/pipe.png)

"Which visitors sent the most requests?"

```bash
cut -d' ' -f1 access.log | sort | uniq -c | sort -rn | head -5
```

```text
    340 203.0.113.77
    243 10.20.8.153
    229 10.20.4.165
```

Read it like a sentence: take the first word of each line, sort them, count equal ones, the largest first, only five. You build it **step by step**: type the first part, look at it, add the next part.

## The seven tools

| Tool | Does | Example |
|---|---|---|
| `grep` | keeps lines with a word | `grep ' 503 ' access.log` |
| `cut` | takes one column | `cut -d, -f3 orders.csv` |
| `sort` | sorts (`-n` numbers, `-r` backwards) | `sort -rn` |
| `uniq -c` | counts equal neighbours, so sort first! | `sort \| uniq -c` |
| `sed` | replaces | `sed 's/old/new/g'` |
| `awk` | calculates with columns | `awk '{ s += $5 } END { print s }'` |
| `wc -l` | counts lines | `grep -c` does it, too |

And `jq` for logs made of JSON, as our backend writes them.

`awk` looks frightening, but you need only this: `$1` is the first word, `$NF` the last one, `{ ... }` happens for each line, `END { ... }` at the end.

## The whole story of the Friday

If you put such lines into a file, you have a tool. Ours has 50 lines of code:

```bash
./ops-kit/logreport.sh access.log
```

```text
24385 requests, 210 server errors (0.86%), 0 times "too many requests"

Slowest addresses (95% are faster than this)
  1670 ms    1939 requests  GET /api/ops/kpis
   529 ms    1605 requests  POST /api/auth/login

The worst minutes
    23 errors  26/Nov/2027:14:13
    22 errors  26/Nov/2027:14:08

Somebody guesses passwords? (20 or more failed logins)
   339  203.0.113.77   AND THEN GOT IN: change this password now
```

Priya asked why it was slow. The first answer: the page with the key numbers takes 1.7 seconds, and between 14:08 and 14:15 the database could not keep up.

But look at the last line. Somebody tried 339 passwords, **and the 340th one was right**. Nobody asked about it. This is why it is worth reading logs even if you search for something else.

You call Meera now, not on Monday.

## Where does the output go?

Each program has two exits: normal output (1) and errors (2). You can send them to different places:

```bash
./report.sh > report.txt            # output into a file. Overwrites it!
./report.sh >> report.txt           # adds to the end
./report.sh 2> problems.txt         # only the errors
./report.sh > all.txt 2>&1          # both
```

The one with a single `>` deletes the old file before the program starts. `sort list.txt > list.txt` gives you an empty file. Everybody does it once.

## Names with spaces

`old camera backup.raw` are three words for the shell. Put quotes around every variable: `"$file"`. Always, also if you are sure. It is the most frequent mistake in shell scripts, and the most boring one.

## Try it

```bash
python3 make_logs.py access.log
```

How many different visitors were there? How many requests at 14:00 to 14:59? One line each.

<details>
<summary>One way</summary>

`cut -d' ' -f1 access.log | sort -u | wc -l` and `grep -c '27:14:' access.log`

</details>

## What goes wrong

- **`uniq` without `sort`.** It only compares neighbours, so the numbers are too small, and nothing tells you.
- **`cat huge.log`.** The terminal is busy for a minute. Use `less`, or `tail -f` to watch live.
- **A report made of 300 letters in one line.** If somebody else must read it, it belongs into a script with comments.

## Remember

- Small tools and a pipe answer most questions about a log.
- Build a long line step by step and look at each step.
- `>` overwrites. Quotes around every variable.

## Check yourself

**1. Why does `sort` stand before `uniq -c`?**

<details>
<summary>Answer</summary>

`uniq` only counts equal lines that follow each other. Sorting puts equal ones next to each other.

</details>

**2. What does `$NF` mean in awk, and when is it safer than `$2`?**

<details>
<summary>Answer</summary>

The last word of the line. If a name in between can hold spaces, the number of words changes, but the last one stays the last.

</details>

**3. You run `sort list.txt > list.txt`. What do you have now?**

<details>
<summary>Answer</summary>

An empty file. The shell empties the target before `sort` begins to read. Write to another name and then rename it.

</details>

Next: [Lesson 9.3, Who may what?](03-who-may-what.md)
