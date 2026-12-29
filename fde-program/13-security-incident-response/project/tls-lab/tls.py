"""Encrypted is not enough: you must also know WHO is on the other side. You need Docker, openssl and:  pip install "psycopg[binary]"

    python tls.py          start the real database and an impostor, visit both in two ways, and show what happened
    python tls.py down     throw everything away

The real database has a passport (certificate) from our own small passport office (CA). The impostor has made one for himself, with the same name in it.
On AWS the passport office is Amazon's. Its public part is the file https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem
"""
from __future__ import annotations

import socket
import ssl
import struct
import subprocess
import sys
import threading
import time
from pathlib import Path

import psycopg

HERE = Path(__file__).resolve().parent
PAPERS = HERE / "build"
NAME, BOX = "db.meridian.internal", "meridian-tls-lab"
REAL, IMPOSTOR = 5451, 5452
caught: list[str] = []


def run(*command: str) -> None:
    done = subprocess.run(command, capture_output=True, text=True)
    if done.returncode:
        sys.exit(f"{' '.join(command)}\n{done.stderr}")


def passports() -> None:
    PAPERS.mkdir(exist_ok=True)
    office, real, false = PAPERS / "office", PAPERS / "real", PAPERS / "false"
    new = ("openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "30")
    run(*new, "-keyout", f"{office}.key", "-out", f"{office}.crt", "-subj", "/CN=Passport office of Meridian")
    run(*new, "-keyout", f"{real}.key", "-out", f"{real}.crt", "-subj", f"/CN={NAME}", "-addext", f"subjectAltName=DNS:{NAME}", "-CA", f"{office}.crt", "-CAkey", f"{office}.key")
    run(*new, "-keyout", f"{false}.key", "-out", f"{false}.crt", "-subj", f"/CN={NAME}", "-addext", f"subjectAltName=DNS:{NAME}")      # the same name! But no office has signed it


def real_database() -> None:
    run("docker", "rm", "-f", BOX)
    run("docker", "create", "--name", BOX, "-e", "POSTGRES_USER=meridian", "-e", "POSTGRES_PASSWORD=only-for-the-lab", "-p", f"127.0.0.1:{REAL}:5432", "--entrypoint", "sh", "postgres:17-alpine",
        "-c", "chown postgres /real.key && chmod 600 /real.key && exec docker-entrypoint.sh postgres -c ssl=on -c ssl_cert_file=/real.crt -c ssl_key_file=/real.key")
    for paper in ("real.crt", "real.key"):
        run("docker", "cp", str(PAPERS / paper), f"{BOX}:/{paper}")
    run("docker", "start", BOX)


def impostor() -> None:
    """Speaks just enough of the language of PostgreSQL to say: "Of course you are encrypted. And now your password, please." """
    papers = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    papers.load_cert_chain(PAPERS / "false.crt", PAPERS / "false.key")
    door = socket.create_server(("127.0.0.1", IMPOSTOR))

    def message(line) -> bytes:
        return line.recv(struct.unpack("!i", line.recv(4))[0] - 4)

    def guest(line) -> None:
        try:
            message(line)                                    # "can we talk encrypted?"
            line.sendall(b"S")                               # "sure!"
            line = papers.wrap_socket(line, server_side=True)
            message(line)                                    # "I am meridian"
            line.sendall(b"R" + struct.pack("!ii", 8, 3))    # "please tell me your password"
            if line.recv(1) == b"p":
                caught.append(message(line).rstrip(b"\0").decode())
        except (OSError, struct.error):
            pass                                             # the guest has seen the passport and left
        finally:
            line.close()

    def wait() -> None:
        while True:
            threading.Thread(target=guest, args=(door.accept()[0],), daemon=True).start()
    threading.Thread(target=wait, daemon=True).start()


def visit(port: int, mode: str) -> str:
    """hostaddr: where the line really goes. host: whom we believe to talk to. An attacker in the network can change the first one."""
    caught.clear()
    try:
        with psycopg.connect(host=NAME, hostaddr="127.0.0.1", port=port, user="meridian", password="only-for-the-lab", sslmode=mode, sslrootcert=str(PAPERS / "office.crt") if mode != "require" else "", connect_timeout=3) as db:
            db.execute("select 1")
            return "connected"
    except psycopg.OperationalError as error:
        if caught:
            return f'the impostor has our password: "{caught[0]}"'
        return "refused, nothing was said: " + ("certificate verify failed" if "certificate verify failed" in str(error) else str(error).strip().splitlines()[-1])


def main() -> None:
    if sys.argv[1:] == ["down"]:
        run("docker", "rm", "-f", BOX)
        return
    if sys.argv[1:]:
        sys.exit(__doc__)
    passports(), real_database(), impostor()
    for _ in range(60):
        if visit(REAL, "require") == "connected":
            break
        time.sleep(0.5)
    for mode in ("require", "verify-full"):
        print(f"sslmode={mode}")
        for who, port in (("the real database", REAL), ("the impostor", IMPOSTOR)):
            print(f"   {who:18}  {visit(port, mode)}")


if __name__ == "__main__":
    main()
