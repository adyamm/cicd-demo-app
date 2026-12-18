import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from urllib.parse import parse_qs, urlsplit

from src.calculator import add


def handle_request(request_target):
    url = urlsplit(request_target)

    if url.path == "/health":
        return 200, {"status": "ok"}

    if url.path == "/add":
        params = parse_qs(url.query)
        try:
            a = int(params["a"][0])
            b = int(params["b"][0])
        except (KeyError, ValueError):
            return 400, {"error": "a and b must be integers"}

        return 200, {"result": add(a, b)}

    return 404, {"error": "Not found"}


class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, data = handle_request(self.path)
        body = json.dumps(data).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    with HTTPServer(("0.0.0.0", 8080), RequestHandler) as server:
        server.serve_forever()
