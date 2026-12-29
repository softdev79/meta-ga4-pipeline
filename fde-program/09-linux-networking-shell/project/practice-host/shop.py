"""A very small shop. The previous developer started it by hand, in a terminal. Your job: make it a real service."""
import os
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DATABASE = os.environ.get("SHOP_DB", "/srv/shop/shop.db")


class Shop(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/crash":
            os._exit(1)  # a bug that a visitor can reach. It happens to everybody once.
        try:
            with sqlite3.connect(f"file:{DATABASE}?mode=ro", uri=True) as db:
                status, text = 200, f"{db.execute('SELECT count(*) FROM orders').fetchone()[0]} orders\n"
        except sqlite3.Error as problem:
            status, text = 503, f"no database: {problem}\n"
        self.send_response(status)
        self.end_headers()
        self.wfile.write(text.encode())


if __name__ == "__main__":
    port = int(os.environ.get("SHOP_PORT", "8000"))
    print(f"shop listens on port {port} with {DATABASE}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), Shop).serve_forever()
