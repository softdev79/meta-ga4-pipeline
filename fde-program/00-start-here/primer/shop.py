"""Day 7: a small server and a small client, only with what Python brings along."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

ORDERS = {"1001": {"customer": "Anita", "state": "packed"}, "1002": {"customer": "Bharat", "state": "on the way"}}


class Shop(BaseHTTPRequestHandler):
    def do_GET(self):
        number = self.path.removeprefix("/orders/")
        found = ORDERS.get(number)
        self.send_response(200 if found else 404)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(found or {"error": f"there is no order {number}"}).encode() + b"\n")


if __name__ == "__main__":
    print("The shop is open: http://127.0.0.1:8099/orders/1001   (stop with Ctrl+C)")
    HTTPServer(("127.0.0.1", 8099), Shop).serve_forever()
