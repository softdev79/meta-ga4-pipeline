"""The small programs that run inside the network lab. Only the Python standard library."""
import json
import socket
import socketserver
import struct
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def orders() -> str:
    """The shop asks the database how many orders there are."""
    with socket.create_connection(("db.meridian.internal", 5432), timeout=1.5) as db:
        return db.recv(100).decode().strip()


class Shop(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        try:
            status, text = 200, f"The shop is open. The database says: {orders()}\n"
        except OSError as problem:
            status, text = 502, f"The shop is up, but the database does not answer: {problem}\n"
        if self.path == "/catalogue":
            text += "All our products. " * 2000  # a big page needs many full packets
        self.send_response(status)
        self.send_header("Content-Length", str(len(text.encode())))
        self.end_headers()
        self.wfile.write(text.encode())

    def log_message(self, *args) -> None:
        pass


def greeter(port: int, text: str) -> None:
    class Hello(socketserver.BaseRequestHandler):
        def handle(self) -> None:
            self.request.sendall(text.encode() + b"\n")

    socketserver.ThreadingTCPServer.allow_reuse_address = True
    socketserver.ThreadingTCPServer(("0.0.0.0", port), Hello).serve_forever()


def names(address: str, file: str) -> None:
    """A name server in 20 lines. It reads the file for every question, so you can change it while it runs."""
    server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server.bind((address, 53))
    while True:
        question, who = server.recvfrom(512)
        labels, at = [], 12
        while question[at]:
            labels.append(question[at + 1:at + 1 + question[at]].decode())
            at += question[at] + 1
        kind = struct.unpack(">H", question[at + 1:at + 3])[0]
        with open(file, encoding="utf-8") as f:
            found = json.load(f).get(".".join(labels).lower())
        answer = struct.pack(">HHHIH4s", 0xC00C, 1, 1, 5, 4, socket.inet_aton(found)) if found and kind == 1 else b""
        flags = 0x8180 if found else 0x8183  # 3 at the end means: this name does not exist
        server.sendto(question[:2] + struct.pack(">HHHHH", flags, 1, 1 if answer else 0, 0, 0) + question[12:at + 5] + answer, who)


if __name__ == "__main__":
    what, *more = sys.argv[1:]
    if what == "shop":
        ThreadingHTTPServer((more[0], 8000), Shop).serve_forever()
    elif what == "tcp":
        greeter(int(more[0]), more[1])
    else:
        names(more[0], more[1])
