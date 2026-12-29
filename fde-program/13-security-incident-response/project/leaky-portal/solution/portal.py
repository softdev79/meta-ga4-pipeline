"""The same portal, all ten holes closed. Compare: git diff --no-index portal.py solution/portal.py
Look here only after you have tried it yourself. There is more than one good way."""
import base64
import hashlib
import hmac
import html
import ipaddress
import json
import logging
import os
import re
import secrets
import socket
import sqlite3
import time
import urllib.request
import uuid
from pathlib import Path
from urllib.parse import urlparse

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse
from pydantic import BaseModel, ConfigDict, Field

HERE = Path(__file__).resolve().parents[1]
SECRET = os.environ.get("PORTAL_SECRET") or secrets.token_hex(32)      # 5: long, random, and not in the repository. 10: the AWS key is gone, a server gets its rights from a role
DB = HERE / "build" / "portal.db"
FREE_TRIES, PAUSE = 5, 30                                              # 9
app = FastAPI()                                                        # 10: no debug mode
log = logging.getLogger("portal")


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
        CREATE TABLE messages (id INTEGER PRIMARY KEY, user_id INTEGER, text TEXT);
        CREATE TABLE wrong_logins (name TEXT PRIMARY KEY, tries INTEGER, last_at REAL);""")
    for id, name, word, role, company in ((1, "asha", "sunrise123", "supplier", "Sunrise Textiles"), (2, "ravi", "monsoon2024", "supplier", "Ravi Kitchenware"), (3, "neha", "Vf9#kelp-Tram-61", "staff", "Meridian Retail")):
        con.execute("INSERT INTO users VALUES (?,?,?,?,?,?)", (id, name, keep(word), role, company, "9800000000"))
    con.executemany("INSERT INTO invoices VALUES (?,?,?,?,?)", [(101, 1, "ST-2031", 48_200_00, "account ...4411"), (102, 2, "RK-0077", 91_750_00, "account ...9032"), (103, 1, "ST-2032", 12_900_00, "account ...4411")])
    con.commit()
    con.close()


def keep(password: str, salt: bytes | None = None) -> str:
    """4: slow on purpose, and with some salt, so that two equal passwords look different."""
    salt = salt or secrets.token_bytes(16)
    return salt.hex() + "$" + hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1).hex()


def fits(password: str, kept: str) -> bool:
    return hmac.compare_digest(keep(password, bytes.fromhex(kept.split("$")[0])), kept)


NOBODY = keep("nobody has this password")


def make_token(user: dict) -> str:
    body = base64.urlsafe_b64encode(json.dumps({"id": user["id"], "until": time.time() + 8 * 3600}).encode()).decode()
    return body + "." + hmac.new(SECRET.encode(), body.encode(), "sha256").hexdigest()


def who(authorization: str) -> dict:
    try:
        body, sign = authorization.removeprefix("Bearer ").split(".")
        if not hmac.compare_digest(hmac.new(SECRET.encode(), body.encode(), "sha256").hexdigest(), sign):
            raise ValueError
        claims = json.loads(base64.urlsafe_b64decode(body))
        if claims["until"] < time.time():
            raise ValueError
        return sql("SELECT id, name, role, company, phone FROM users WHERE id = ?", claims["id"])[0]      # 5, 8: the role comes from our database, never from the visitor
    except (ValueError, KeyError, IndexError):
        raise HTTPException(401, "Please log in") from None


@app.exception_handler(Exception)
def broken(request: Request, error: Exception) -> JSONResponse:
    number = uuid.uuid4().hex[:8]
    log.error("error %s at %s", number, request.url.path, exc_info=error)
    return JSONResponse({"error": "Something went wrong. Please tell us this number", "number": number}, 500)      # 10: the details stay in our log


class Login(BaseModel):
    name: str = Field(max_length=40)
    password: str = Field(max_length=200)


def take_a_try(name: str) -> None:
    """9: five tries are free, then one every 30 seconds. Count first, check the password afterwards."""
    old = next(iter(sql("SELECT tries, last_at FROM wrong_logins WHERE name = ?", name)), {"tries": 0, "last_at": 0})
    if old["tries"] >= FREE_TRIES and time.time() < old["last_at"] + PAUSE:
        raise HTTPException(429, "Too many tries. Please wait half a minute", {"Retry-After": str(PAUSE)})
    sql("INSERT INTO wrong_logins VALUES (?, 1, ?) ON CONFLICT (name) DO UPDATE SET tries = tries + 1, last_at = excluded.last_at", name, time.time())


@app.post("/login")
def login(body: Login) -> dict:
    take_a_try(body.name)
    user = next(iter(sql("SELECT * FROM users WHERE name = ?", body.name)), None)      # 1: the name is a value, never a part of the SQL
    if not fits(body.password, user["password"] if user else NOBODY) or not user:
        raise HTTPException(401, "Wrong name or password")
    sql("DELETE FROM wrong_logins WHERE name = ?", body.name)
    return {"token": make_token(user), "hello": user["company"]}


@app.get("/me")
def me(authorization: str = Header("")) -> dict:
    return who(authorization)


class Change(BaseModel):
    model_config = ConfigDict(extra="ignore")
    phone: str = Field(pattern=r"^\d{10}$")                            # 8: a list of what may be changed, not a list of what may not


@app.patch("/me")
def change_me(body: Change, authorization: str = Header("")) -> dict:
    """Suppliers change their phone number here."""
    sql("UPDATE users SET phone = ? WHERE id = ?", body.phone, who(authorization)["id"])
    return me(authorization)


@app.get("/invoices")
def invoices(authorization: str = Header("")) -> list[dict]:
    return sql("SELECT id, number, amount_paise FROM invoices WHERE user_id = ?", who(authorization)["id"])


@app.get("/invoices/{id}")
def invoice(id: int, authorization: str = Header("")) -> dict:
    user = who(authorization)
    rows = sql("SELECT * FROM invoices WHERE id = ? AND (user_id = ? OR ? = 'staff')", id, user["id"], user["role"])      # 2: is it yours?
    if not rows:
        raise HTTPException(404, "No such invoice")                    # the same answer for "not there" and "not yours"
    return rows[0]


class Message(BaseModel):
    text: str = Field(min_length=1, max_length=2000)


@app.post("/messages", status_code=201)
def write_message(body: Message, authorization: str = Header("")) -> dict:
    sql("INSERT INTO messages (user_id, text) VALUES (?, ?)", who(authorization)["id"], body.text)
    return {"status": "sent"}


@app.get("/staff/messages")
def staff_messages(authorization: str = Header("")) -> HTMLResponse:
    if who(authorization)["role"] != "staff":
        raise HTTPException(403, "Only for the staff of Meridian")
    rows = sql("SELECT company, text FROM messages JOIN users ON users.id = user_id")
    page = "<h1>Messages from our suppliers</h1>" + "".join(f"<p><b>{html.escape(r['company'])}</b>: {html.escape(r['text'])}</p>" for r in rows)      # 3: text stays text
    return HTMLResponse(page, headers={"Content-Security-Policy": "default-src 'none'"})      # and if we forget it once, the browser still runs no program


@app.get("/download", response_class=PlainTextResponse)
def download(file: str) -> str:
    """Price lists and forms, for example /download?file=price-list.txt"""
    folder = (HERE / "files").resolve()
    path = (folder / file).resolve()
    if not path.is_relative_to(folder) or not path.is_file():          # 6: first work out where it really leads, then look if that is inside
        raise HTTPException(404, "No such file")
    return path.read_text()


class NoOtherAddress(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_):                                    # 7: a good address could send us on to a bad one
        return None


def fetch(url: str) -> bytes:
    return urllib.request.build_opener(NoOtherAddress).open(url, timeout=5).read(2000)


class Logo(BaseModel):
    url: str = Field(max_length=300)


@app.post("/logo")
def logo(body: Logo, authorization: str = Header("")) -> dict:
    """The supplier gives the address of a picture, and our server fetches it. (Even better: let him upload it. Then our server fetches nothing.)"""
    who(authorization)
    place = urlparse(body.url)
    try:
        found = {ipaddress.ip_address(a[4][0]) for a in socket.getaddrinfo(place.hostname, 443)} if place.scheme == "https" and place.hostname and re.fullmatch(r"[\w.-]+", place.netloc) else set()
    except OSError:
        found = set()
    if not found or not all(a.is_global for a in found):               # 7: only the public internet. Not our own network, not 169.254.169.254
        raise HTTPException(422, "Please give a public https address")
    data = fetch(body.url)
    return {"bytes": len(data), "preview": data[:300].decode(errors="replace")}
