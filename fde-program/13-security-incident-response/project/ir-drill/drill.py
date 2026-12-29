"""Thursday, 17 December 2026, 06:25. Your phone rings: the budget alarm of Meridian's AWS account. Find out what happened.

    python drill.py start               writes the evidence into the folder "case"
    python drill.py questions           fourteen questions that Meera (security) and Priya (sponsor) will ask you
    python drill.py check 3 13:31       is my answer right?
    python drill.py hint 3              where to look
    python drill.py progress            what you have so far, and how long it took

Everything in the case is invented. The addresses belong to ranges that exist only for examples.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import re
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

CASE = Path(__file__).resolve().parent / "case"
KEY, SECOND_KEY = "AKIA7PRETEND0OLDKEY1", "AKIA7PRETEND0NEWKEY2"
OFFICE, OUR_SERVER, ATTACKER, ATTACKER_2, SCANNER = "203.0.113.9", "203.0.113.50", "198.51.100.23", "192.0.2.200", "203.0.113.77"
BUCKET = "meridian-exports-2023"
at = lambda text: datetime.fromisoformat(f"2026-12-{text}+00:00")


# ---- the evidence ----

def call(when: datetime, name: str, source: str, who: str, ip: str, agent: str, key: str = "", region: str = "us-east-1", asked: dict | None = None, answer: dict | None = None, error: str = "") -> dict:
    event = {"eventTime": f"{when:%Y-%m-%dT%H:%M:%SZ}", "eventSource": f"{source}.amazonaws.com", "eventName": name, "awsRegion": region, "sourceIPAddress": ip, "userAgent": agent,
             "userIdentity": {"type": "IAMUser", "userName": who, "accessKeyId": key} if key else {"type": "AssumedRole", "arn": f"arn:aws:sts::123456789012:assumed-role/{who}"}, "requestParameters": asked, "responseElements": answer}
    return event | ({"errorCode": error} if error else {})


def cloudtrail(r: random.Random) -> list[dict]:
    events = []
    script, cli = "Boto3/1.26.4 Python/3.9.13 Linux/5.10", "aws-cli/2.27.1 Python/3.13.3 Linux/6.1 exe/x86_64"
    for day in range(10, 17):                       # the nightly export of an old script. Nobody has thought about it since 2023
        for n, name in enumerate(("sales", "stock", "returns")):
            events.append(call(at(f"{day} 20:30:0{n * 3}"), "PutObject", "s3", "report-export", OUR_SERVER, script, KEY, asked={"bucketName": BUCKET, "key": f"nightly/{name}-2026-12-{day}.csv"}))
    for _ in range(260):                            # daily life
        when = at("10 03:30:00") + timedelta(minutes=r.randrange(9_400))
        who, name, source, ip = r.choice([("meridian-live-server/i-0a1b2c3d", "GetParameter", "ssm", OUR_SERVER), ("meridian-live-server/i-0a1b2c3d", "PutMetricData", "monitoring", OUR_SERVER), ("meridian-agent/handler", "GetItem", "dynamodb", "lambda.amazonaws.com"),
                                          ("Operator/arjun", "DescribeInstances", "ec2", OFFICE), ("Operator/daniel", "GetCostAndUsage", "ce", OFFICE), ("ReadOnly/priya", "DescribeAlarms", "monitoring", OFFICE)])
        events.append(call(when, name, source, who, ip, "Boto3/1.45.9" if ip != OFFICE else "Mozilla/5.0 (Windows NT 10.0) Chrome/143.0"))
    evil = lambda when, name, source, **more: events.append(call(at(f"16 {when}"), name, source, "report-export", more.pop("ip", ATTACKER), cli, more.pop("key", KEY), **more))
    evil("13:31:08", "GetCallerIdentity", "sts")
    evil("13:31:40", "ListBuckets", "s3")
    evil("13:32:05", "ListUsers", "iam", error="AccessDenied")
    evil("13:32:21", "GetAccountSummary", "iam", error="AccessDenied")
    evil("13:33:02", "ListAttachedUserPolicies", "iam", asked={"userName": "report-export"})
    for n, region in enumerate(("us-east-1", "us-west-2", "eu-west-1", "eu-north-1", "ap-south-1", "ap-northeast-1", "ap-southeast-1", "sa-east-1", "ca-central-1")):
        evil(f"13:3{4 + n // 6}:{10 + n % 6 * 8}", "DescribeInstances", "ec2", region=region)
    evil("13:38:47", "ListFunctions20150331", "lambda", error="AccessDenied")
    evil("13:39:15", "DescribeDBInstances", "rds", error="AccessDenied")
    evil("13:47:12", "ListObjects", "s3", asked={"bucketName": BUCKET})
    for month in range(1, 13):
        evil(f"13:49:{month * 4:02}", "GetObject", "s3", asked={"bucketName": BUCKET, "key": f"sales/sales-2023-{month:02}.csv"})
    evil("13:50:31", "GetObject", "s3", asked={"bucketName": BUCKET, "key": "customers/customers-2023-11.csv"})
    evil("13:50:58", "GetObject", "s3", asked={"bucketName": BUCKET, "key": "README.txt"})
    evil("14:05:33", "CreateAccessKey", "iam", asked={"userName": "report-export"}, answer={"accessKey": {"userName": "report-export", "accessKeyId": SECOND_KEY, "status": "Active"}})
    evil("14:06:10", "CreateUser", "iam", asked={"userName": "aws-support"}, error="AccessDenied")
    evil("14:07:02", "StopLogging", "cloudtrail", asked={"name": "all-regions"}, error="AccessDenied")
    for n, (region, count, error) in enumerate((("eu-north-1", 8, "Client.VcpuLimitExceeded"), ("eu-north-1", 4, "Client.VcpuLimitExceeded"), ("ap-northeast-1", 4, ""), ("sa-east-1", 4, "Client.InsufficientInstanceCapacity"), ("sa-east-1", 2, ""))):
        servers = {"instancesSet": {"items": [{"instanceId": f"i-0{r.randrange(16**8):08x}"} for _ in range(count)]}}
        evil(f"14:2{n}:{11 + n * 7}", "RunInstances", "ec2", region=region, asked={"instanceType": "c7i.2xlarge", "minCount": count, "maxCount": count, "userData": "<sensitiveDataRemoved>"}, answer=None if error else servers, error=error)
    events.append(call(at("17 00:12:44"), "GetCallerIdentity", "sts", "report-export", ATTACKER_2, cli, SECOND_KEY))
    events.append(call(at("17 00:13:20"), "DescribeInstances", "ec2", "report-export", ATTACKER_2, cli, SECOND_KEY, region="ap-northeast-1"))
    return sorted(events, key=lambda e: e["eventTime"])


def web_log(r: random.Random) -> list[str]:
    lines = []
    say = lambda when, ip, what, status, agent: lines.append((when, f'{ip} - - [{when:%d/%b/%Y:%H:%M:%S} +0000] "{what} HTTP/2.0" {status} {r.randrange(180, 4000)} "-" "{agent}"'))
    for _ in range(700):
        say(at("16 11:00:00") + timedelta(seconds=r.randrange(14 * 3600)), r.choice([OFFICE, OFFICE, "203.0.113.21", "203.0.113.34"]), r.choice(["GET /", "GET /api/orders?limit=50", "GET /api/ops/kpis", "GET /api/stock?warehouse=BHI", "POST /api/orders"]), 200, "Mozilla/5.0 Chrome/143.0")
    for n, path in enumerate(["/wp-login.php", "/.env", "/xmlrpc.php", "/phpmyadmin/", "/.git/config", "/admin.php"] * 40):      # the normal rain of the internet
        say(at("16 13:05:00") + timedelta(seconds=n * 4), SCANNER, f"GET {path}", 404, "Mozilla/5.0 zgrab/0.x")
    for n, status in enumerate([401, 401, 401, 401, 401, 429, 429]):
        say(at("16 14:41:00") + timedelta(seconds=n * 3), ATTACKER, "POST /api/auth/login", status, "python-requests/2.32.5")
    return [line for _, line in sorted(lines)]


def customers(r: random.Random) -> list[dict]:
    first, last, cities = "Aarav Diya Kabir Meera Rohan Isha Vikram Neha Farhan Lakshmi Joseph Simran".split(), "Sharma Patel Reddy Khan Nair Iyer Das Singh Fernandes Bose".split(), "Pune Mumbai Bengaluru Delhi Chennai Jaipur Kochi".split()
    rows = [{"customer_no": 20_000 + n, "name": f"{r.choice(first)} {r.choice(last)}", "email": f"customer{n}@example.com", "phone": f"98{n:08}", "city": r.choice(cities)} for n in range(1_135)]
    rows += [dict(x) for x in r.sample(rows, 37)]                      # the old export wrote some people twice
    rows += [{"customer_no": 90_000 + n, "name": "TEST TEST", "email": f"test{n}@meridian.example", "phone": "0000000000", "city": "Pune"} for n in range(12)]
    r.shuffle(rows)
    return rows


STORY = """# What you know at 06:25

**E-mail from AWS Budgets, 17 December, 06:25 (Indian time):** "Meridian monthly: ACTUAL cost has passed 80% of your budget. Budget 60.00 USD, actual 51.37 USD." Yesterday it was 21 USD.

**Chat of the project, times in Indian time (UTC + 5:30)**

    16 Dec 10:12  Harish    The nightly export still runs with that old user from 2023. We wanted to remove it "next sprint".
    16 Dec 18:52  Karan     (agency) Pushed the report script to my own GitHub, so that I can finish it at home. All good!
    16 Dec 19:03  Arjun     Somebody is knocking at the shop with strange addresses like wp-login.php. The log is full of it. Are we attacked?
    16 Dec 21:15  Sofia     Copilot works fine today, thank you!
    17 Dec 06:27  Priya     I see an alarm about money. Is that us? I have a call with the board at 10:00.

**Files in this folder**

- `cloudtrail.jsonl`: every call to AWS, one per line. Times in UTC!
- `web-access.log`: the visits of the website. Times in UTC.
- `customers-2023-11.csv`: a copy of a file from the bucket meridian-exports-2023 (invented people).

You are the one who is awake. Do not switch anything off before you know what depends on it. But do not wait for a perfect picture either.
"""


def write_case() -> None:
    r = random.Random(1712)
    CASE.mkdir(exist_ok=True)
    (CASE / "README.md").write_text(STORY, encoding="utf-8")
    (CASE / "cloudtrail.jsonl").write_text("".join(json.dumps(e) + "\n" for e in cloudtrail(r)))
    (CASE / "web-access.log").write_text("\n".join(web_log(r)) + "\n")
    with (CASE / "customers-2023-11.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["customer_no", "name", "email", "phone", "city"])
        w.writeheader()
        w.writerows(customers(r))
    if not (CASE / "answers.json").exists():
        (CASE / "answers.json").write_text(json.dumps({"start": time.time(), "right": {}, "tries": 0, "hints": []}))


# ---- the questions ----

# question, the right answers (pattern), hint, explanation
QUESTIONS = [
    ("Which access key did the attacker use first?", KEY, "Which user suddenly works from an address that he never used before? Look at userIdentity.accessKeyId.", "The key of the user report-export, made in 2023 and never changed."),
    ("From which address did the attacker come?", re.escape(ATTACKER), "jq -r 'select(.userIdentity.userName==\"report-export\") | .sourceIPAddress' cloudtrail.jsonl | sort | uniq -c", "Our own server has another address. One user, two places at the same time: that is the signal."),
    ("When was the first call of the attacker? (UTC, for example 09:15)", r"13:31(:08)?", "Take only the lines with that address and sort them by eventTime.", "GetCallerIdentity is what everybody asks first with a stolen key: \"who am I?\""),
    ("How many minutes after the script was pushed to GitHub was that?", r"9", "The chat has Indian time, CloudTrail has UTC. 18:52 minus 5:30 is ...", "Programs read everything that is pushed to public repositories, all day. Minutes, not days."),
    ("Which file with personal data did they copy? (its name in the bucket)", r"(customers/)?customers-2023-11\.csv", "eventName GetObject, and look at requestParameters.key.", "This makes the incident a data breach, and starts the clock for the reports."),
    ("How many different customers are in that file, without our own test entries?", r"1,?135", "Some people are in the file twice. And our test entries have an address @meridian.example.", "1,184 lines, minus 37 that are there twice, minus 12 tests. Say an exact number, or say that you do not know it yet."),
    ("They tried to blind us, and it did not work. Which call was it?", "StopLogging", "Which calls have an errorCode? One of them would have been very bad for us.", "The old user had no right to touch CloudTrail. Small rights turned a disaster into an incident."),
    ("How many servers did they really start?", r"6", "RunInstances, but only the lines without errorCode. Count the items in the answer.", "Mostly they look for digital money on your bill. Three other tries failed: too many processors, no capacity."),
    ("In which two regions do these servers run?", r"(ap-northeast-1\W+(and\W+)?sa-east-1|sa-east-1\W+(and\W+)?ap-northeast-1)", "awsRegion. You will not see these servers in the console as long as you look only at us-east-1.", "Regions where you never work. Lock them (service control policy), then this cannot happen."),
    ("You switch the stolen key off. But they are still inside. Which key do they use now?", SECOND_KEY, "Did they make something that lets them come back? Look for calls that begin with Create.", "They made a second key for the same user at 14:05. Always look for what they left behind before you say \"it is over\"."),
    ("One address makes a lot of noise in the web log, but has nothing to do with this. Which one?", re.escape(SCANNER), "cut -d' ' -f1 web-access.log | sort | uniq -c | sort -rn, then look at what they ask for and at the answers.", "wp-login.php, always 404. This rain falls on every website, every day. Arjun was right to ask, and it is not our problem today."),
    ("Did the attacker get into the shop itself? (yes or no)", r"no", "Search the web log for the address of the attacker. What did the shop answer?", "Five wrong passwords, then 429 \"too many tries\". The limit for logins did its work."),
    ("What will stop working when you switch the old user off?", r".*(export|nightly|report).*", "Who else uses this key, and when? Look at 20:30.", "The nightly export uses the same key. Tell Harish, and make the export run once by hand with a role."),
    ("We noticed it at 06:25 Indian time. Until when must the report be at CERT-In? (Indian time)", r"12:25", "The directions of CERT-In from April 2022 give you six hours after noticing.", "Six hours after you notice it, also when you do not know everything yet. Meera sends it, you give her the facts."),
]


def answers() -> dict:
    if not (CASE / "answers.json").exists():
        sys.exit("First: python drill.py start")
    return json.loads((CASE / "answers.json").read_text())


def number(text: str) -> int:
    if not text.isdigit() or not 1 <= int(text) <= len(QUESTIONS):
        sys.exit(f"Choose a question from 1 to {len(QUESTIONS)}")
    return int(text)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=["start", "questions", "check", "hint", "progress"])
    p.add_argument("rest", nargs="*")
    a = p.parse_args()
    if a.what == "start":
        write_case()
        print(f"The evidence is in {CASE}. Begin with README.md. The clock runs. Then: python drill.py questions")
        return
    state = answers()
    if a.what == "questions":
        for n, (question, *_) in enumerate(QUESTIONS, 1):
            print(f"{'x' if str(n) in state['right'] else ' '} {n:2}. {question}")
    elif a.what == "hint":
        n = number(a.rest[0] if a.rest else "")
        state["hints"] = sorted({*state["hints"], n})
        print(QUESTIONS[n - 1][2])
    elif a.what == "check":
        if len(a.rest) < 2:
            p.error("say: check NUMBER ANSWER")
        n, given = number(a.rest[0]), " ".join(a.rest[1:]).strip()
        state["tries"] += 1
        if re.fullmatch(QUESTIONS[n - 1][1], given, re.I):
            state["right"].setdefault(str(n), round((time.time() - state["start"]) / 60, 1))
            print(f"Right. {QUESTIONS[n - 1][3]}")
        else:
            print(f"No. Look again, or: python drill.py hint {n}")
    elif a.what == "progress":
        minutes = max(state["right"].values(), default=0)
        print(f"{len(state['right'])} of {len(QUESTIONS)} right, {state['tries']} tries, {len(state['hints'])} hints, last answer after {minutes:.0f} minutes")
        if len(state["right"]) == len(QUESTIONS):
            print("You know enough to act and to inform. Next: contain.py, then write the report (templates/incident-report.md).")
    (CASE / "answers.json").write_text(json.dumps(state))


if __name__ == "__main__":
    main()
