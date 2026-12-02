from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Receiver(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)

        print(f"\nPOST {self.path} from {self.client_address[0]}")
        print(body.decode("utf-8", errors="replace"), flush=True)

        self.send_response(204)
        self.end_headers()


if __name__ == "__main__":
    with ThreadingHTTPServer(("0.0.0.0", 8000), Receiver) as server:
        print("listening on port 8000")
        server.serve_forever()