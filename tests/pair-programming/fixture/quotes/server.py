import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from quotes import config
from quotes.client import QuoteClient, QuoteError
from quotes.portfolio import portfolio_value

client = QuoteClient()


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        holdings = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        try:
            status, body = 200, {"value": str(portfolio_value(holdings, client))}
        except QuoteError as e:
            status, body = 502, {"error": f"no quote for {e}"}
        self.send_response(status)
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())


if __name__ == "__main__":
    ThreadingHTTPServer(("", config.PORT), Handler).serve_forever()
