"""Minimal stdlib HTTP server — zero dependencies."""
from http.server import HTTPServer, BaseHTTPRequestHandler

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"OK - preview tracking works!")

print("Test server listening on :8000", flush=True)
HTTPServer(("0.0.0.0", 8000), H).serve_forever()
