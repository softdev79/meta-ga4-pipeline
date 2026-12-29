# Lesson 2.2: A project that others can run

*Reading: 12 minutes. You need: lesson 2.1.*

The old script had one line that everybody has written once in their life:

```python
path = "C:/Users/karan/Desktop/new/export_FINAL_2.csv"
```

Karan left the company in summer. His laptop is gone, and the script with it nearly too.

A program that only its author can start is not finished. In this lesson you see how a Python project looks when somebody else has to run it, repair it and read it at three in the morning.

## The folder

```text
project/
  pyproject.toml              what it is called, what it needs, which Python
  src/meridian_ingest/        the program, one file for one job
  tests/                      the proof that it works
  aws/                        what it needs in the cloud
```

`pyproject.toml` is the passport of the project. The important part is short:

```toml
[project]
name = "meridian-ingest"
requires-python = ">=3.11"
dependencies = ["pydantic>=2.8", "sqlalchemy>=2.0"]

[project.optional-dependencies]
sqlserver = ["pymssql>=2.3"]        # read from the real SQL Server container
aws = ["boto3>=1.40"]               # upload exports to S3
dev = ["pytest>=8", "hypothesis>=6.100", "ruff>=0.6"]
```

Two packages are enough to run it. The rest is optional: who only reads the SQLite file does not need the driver for SQL Server.

A new colleague types three lines and is ready:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python -m pytest
```

`venv` makes a private box for the packages of this project, so two projects cannot fight about versions. `pip install -e` installs your own project as a package, and *editable* means: when you change a file, the change works at once.

## One file, one job

| File | Its job in one sentence |
|---|---|
| `config.py` | Read the settings |
| `sources.py` | Get rows out of the old database |
| `normalise.py` | Turn one messy text into one clean value |
| `models.py` | Say what a correct record looks like |
| `target.py` | Write into the new database |
| `pipeline.py` | Put the pieces together |
| `retry.py`, `logs.py` | Try again. Speak |
| `cli.py` | The commands that you type |

The whole program has about 800 lines, and no file has more than 170. When Bhiwandi invents a new date style, you know the file before you open the editor.

There is a second reason. `pipeline.py` does not know SQL Server. It only knows "something with a method `stream`". So the same program reads from a small file on your laptop, from the real server, and in the tests from a list with ten invented orders.

## Settings come from outside

The same program runs on your laptop, in the test, and in Harish's server room. Only the settings are different. They do not belong in the code:

```python
@dataclass(frozen=True)
class Settings:
    source: str = field(default_factory=lambda: os.getenv("LEGACY_SOURCE", "sqlite"))
    legacy_host: str = field(default_factory=lambda: os.getenv("LEGACY_HOST", "127.0.0.1"))
    # repr=False keeps the password out of logs and error messages, even by accident
    legacy_password: str = field(default_factory=lambda: os.getenv("LEGACY_PASSWORD", ""), repr=False)
    batch_size: int = field(default_factory=lambda: int(os.getenv("BATCH_SIZE", "500")))
```

`os.getenv` reads an **environment variable**, a value that you set in the terminal before the start:

```bash
BATCH_SIZE=100 python -m meridian_ingest run
```

Look at `repr=False`. When Python prints this object, for example in an error message, it leaves the password out. Somebody will print it one day. Log files get copied, mailed and pasted into chats, so think of it now.

And if the password is missing, the program says it in words, at once:

```text
LEGACY_PASSWORD is not set. Export it first; do not put it in a file you commit.
```

Compare that with what you get when nobody thought about it: a long error from deep inside a database driver, after a minute of waiting.

## Tell the reader what comes in and what goes out

```python
def parse_paise(text: str | int | float | None) -> int:
    """'₹1,299.00', 'Rs. 1,299.00' and ' 1299.00 ' all become 129900."""
```

Python does not force you to write the types. Write them anyway. This line answers three questions without a look at the code: What may I give it? What do I get? In which unit?

The unit is the best part. Money in this program is always **whole paise**. A name like `total` leaves the question open, and one day somebody adds rupees to paise. `total_paise` cannot be misunderstood.

## The program answers with a number

When a program ends, it gives one number back to the system: the **exit code**. 0 means "all good", everything else means "look at me".

| Code | Our program means |
|---|---|
| 0 | Finished, also when some records are parked |
| 1 | An error, for example no connection |
| 2 | Stopped on purpose, because too many records were bad |

Nobody reads this number at three in the morning. But the timetable does, and in Module 9 you teach it to send a message when it is not 0. A script that ends with `except: print("error")` and code 0 tells the timetable that all is well.

## Try it

```bash
python -m meridian_ingest --help
python -m meridian_ingest status; echo "exit code $?"
LEGACY_SOURCE=oracle python -m meridian_ingest run; echo "exit code $?"
ruff check .
```

`ruff` reads your code in a few milliseconds and finds unused imports, forgotten variables and strange constructions. Let it run before every commit. It is never tired and never rude.

## What goes wrong

- **Installing packages without a venv.** After three projects nothing works any more, and nobody knows why.
- **A file `utils.py` with 900 lines.** If you cannot say its job in one sentence, it has several.
- **Settings in the code, "only for now".** A password in a commit stays there for ever, also when you delete it in the next one. Module 13 shows what happens then.
- **`except Exception: pass`.** The most expensive line in Python. The error is still there, only now nobody hears it.

## Remember

- Three commands from `git clone` to green tests.
- One file, one job, one sentence.
- Settings and passwords come from outside, and the exit code tells the truth.

## Check yourself

**1. Why does `pipeline.py` not import the driver for SQL Server?**

<details>
<summary>Answer</summary>

It needs only something that can hand over batches. Which database is behind it is decided in `config.py`. So tests run without a server, and a second source later needs a new class and no change in the pipeline.

</details>

**2. A colleague writes `print(settings)` to look for an error. What do they see of the password?**

<details>
<summary>Answer</summary>

Nothing. `repr=False` leaves the field out. It protects you against accidents, not against people who want to read it: `settings.legacy_password` still works.

</details>

**3. The program parked 238 records and ended with code 0. Is that right?**

<details>
<summary>Answer</summary>

Yes. Parking is its normal work, and the 238 stand in the report. Code 2 comes only when so much is bad that a person should look before anything goes on. If every single bad row rang the bell, people would switch the bell off after a week.

</details>

Next: [Lesson 2.3, Read a little, then forget it](03-read-a-little-then-forget-it.md)
