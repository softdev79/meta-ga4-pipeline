"""Start the portal with a fresh database on your own computer:   python run.py            python run.py --solution
It also starts a pretend "metadata service", the place where a server in AWS finds its own keys. On AWS its address is 169.254.169.254."""
import importlib
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT, KEYS_PORT = 8600, 8601


class Keys(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        body = json.dumps({"RoleName": "portal-server", "AccessKeyId": "ASIA-PRETEND", "SecretAccessKey": "pretend-secret", "Token": "pretend"}).encode()
        self.send_response(200)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_) -> None:
        pass


def keys_service(port: int = KEYS_PORT) -> int:
    server = ThreadingHTTPServer(("127.0.0.1", port), Keys)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server.server_port


if __name__ == "__main__":
    import uvicorn
    portal = importlib.import_module("solution.portal" if "--solution" in sys.argv else "portal")
    portal.new_database()
    keys_service()
    print(f"The portal is open at http://127.0.0.1:{PORT}/docs  (asha / sunrise123)   Stop it with Ctrl+C")
    uvicorn.run(portal.app, host="127.0.0.1", port=PORT, log_level="warning")      # 127.0.0.1: nobody else can reach it
