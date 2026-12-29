"""The supplier portal of Meridian. An agency wrote it in one weekend. It works. And it has ten holes. Your job: close them.

    python run.py            http://127.0.0.1:8600  (only your own computer can reach it. NEVER put this on a server!)
    python attack.py all     what an attacker gets
    python -m pytest tests   green = closed, and the normal things still work
"""
import base64
import hashlib
import hmac
import json
import sqlite3
import time
import traceback
import urllib.request
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse

HERE = Path(__file__).resolve().parent
SECRET = "portal"
AWS_KEY = "AKIA-PRETEND-1234"                # a pretend key. Real ones look like this and end up in real repositories every day
DB = HERE / "build" / "portal.db"
app = FastAPI(debug=True)


def sql(text: str, *values) -> list[dict]:
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    try:
        with con:
            return [dict(r) for r in con.execute(text, values)]
    finally:
        con.close()


def new_database() -> None:
    DB.parent.mkdir(exist_ok=True)
    DB.unlink(missing_ok=True)
    con = sqlite3.connect(DB)
    con.executescript("""
        CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT UNIQUE, password TEXT, role TEXT, company TEXT, phone TEXT);
        CREATE TABLE invoices (id INTEGER PRIMARY KEY, user_id INTEGER, number TEXT, amount_paise INTEGER, bank_account TEXT);
        CREATE TABLE messages (id INTEGER PRIMARY KEY, user_id INTEGER, text TEXT);""")
    for id, name, word, role, company in ((1, "asha", "sunrise123", "supplier", "Sunrise Textiles"), (2, "ravi", "monsoon2024", "supplier", "Ravi Kitchenware"), (3, "neha", "Vf9#kelp-Tram-61", "staff", "Meridian Retail")):
        con.execute("INSERT INTO users VALUES (?,?,?,?,?,?)", (id, name, keep(word), role, company, "9800000000"))
    con.executemany("INSERT INTO invoices VALUES (?,?,?,?,?)", [(101, 1, "ST-2031", 48_200_00, "account ...4411"), (102, 2, "RK-0077", 91_750_00, "account ...9032"), (103, 1, "ST-2032", 12_900_00, "account ...4411")])
    con.commit()
    con.close()


def keep(password: str) -> str:
    return hashlib.md5(password.encode()).hexdigest()


def make_token(user: dict) -> str:
    body = base64.urlsafe_b64encode(json.dumps({"id": user["id"], "role": user["role"]}).encode()).decode()
    return body + "." + hmac.new(SECRET.encode(), body.encode(), "sha256").hexdigest()


def who(authorization: str) -> dict:
    try:
        body, sign = authorization.removeprefix("Bearer ").split(".")
        if hmac.new(SECRET.encode(), body.encode(), "sha256").hexdigest() != sign:
            raise ValueError
        return json.loads(base64.urlsafe_b64decode(body))
    except ValueError:
        raise HTTPException(401, "Please log in") from None


@app.exception_handler(Exception)
def broken(request: Request, error: Exception) -> JSONResponse:
    return JSONResponse({"error": str(error), "trace": traceback.format_exc()}, 500)


@app.post("/login")
def login(body: dict) -> dict:
    rows = sql(f"SELECT * FROM users WHERE name = '{body['name']}' AND password = '{keep(body['password'])}'")
    if not rows:
        raise HTTPException(401, "Wrong name or password")
    return {"token": make_token(rows[0]), "hello": rows[0]["company"]}


@app.get("/me")
def me(authorization: str = Header("")) -> dict:
    return {k: v for k, v in sql("SELECT * FROM users WHERE id = ?", who(authorization)["id"])[0].items() if k != "password"}


@app.patch("/me")
def change_me(body: dict, authorization: str = Header("")) -> dict:
    """Suppliers change their phone number here."""
    id = who(authorization)["id"]
    for field, value in body.items():
        sql(f"UPDATE users SET {field} = ? WHERE id = ?", value, id)
    return me(authorization)


@app.get("/invoices")
def invoices(authorization: str = Header("")) -> list[dict]:
    return sql("SELECT id, number, amount_paise FROM invoices WHERE user_id = ?", who(authorization)["id"])


@app.get("/invoices/{id}")
def invoice(id: int, authorization: str = Header("")) -> dict:
    who(authorization)
    rows = sql("SELECT * FROM invoices WHERE id = ?", id)
    if not rows:
        raise HTTPException(404, "No such invoice")
    return rows[0]


@app.post("/messages", status_code=201)
def write_message(body: dict, authorization: str = Header("")) -> dict:
    sql("INSERT INTO messages (user_id, text) VALUES (?, ?)", who(authorization)["id"], body["text"])
    return {"status": "sent"}


@app.get("/staff/messages", response_class=HTMLResponse)
def staff_messages(authorization: str = Header("")) -> str:
    if who(authorization)["role"] != "staff":
        raise HTTPException(403, "Only for the staff of Meridian")
    rows = sql("SELECT company, text FROM messages JOIN users ON users.id = user_id")
    return "<h1>Messages from our suppliers</h1>" + "".join(f"<p><b>{r['company']}</b>: {r['text']}</p>" for r in rows)


@app.get("/download", response_class=PlainTextResponse)
def download(file: str) -> str:
    """Price lists and forms, for example /download?file=price-list.txt"""
    return (HERE / "files" / file).read_text()


def fetch(url: str) -> bytes:
    return urllib.request.urlopen(url, timeout=5).read(2000)


@app.post("/logo")
def logo(body: dict, authorization: str = Header("")) -> dict:
    """The supplier gives the address of a picture, and our server fetches it."""
    who(authorization)
    data = fetch(body["url"])
    return {"bytes": len(data), "preview": data[:300].decode(errors="replace")}


@app.get("/debug/config")
def debug() -> dict:
    return {"database": str(DB), "secret": SECRET, "aws_key": AWS_KEY, "time": time.time()}
