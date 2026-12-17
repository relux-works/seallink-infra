"""Loopback-only offline proof transport with a public, synthetic fixture."""
import argparse
import hashlib
import json
import threading
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "notary.jcs"
ADDRESS = "ea14cb9f34cc99d6930a879c5ff16ebd8995ce28f1e2abebd1da7a44188bd3f2"
ITEM = "d5faff1b8a403261fd7bae950451d6439ad6b34894a2c151e7ce24ec3c38c254"
OBJECT = "/objects/" + ADDRESS
LOOKUP = "/envelopes/" + quote("seallink-notary/2", safe="") + "/" + ITEM


def routes(data):
    """Identity and bytes are pinned independently. No path supplies a local filename."""
    if hashlib.sha256(data).hexdigest() != ADDRESS:
        raise ValueError("signed fixture address mismatch")
    payload = json.loads(data)["payload"]
    # The pinned fixture uses an ASCII key set and safe integers.
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(encoded).hexdigest() != ITEM or payload["type"] != "seallink-notary/2":
        raise ValueError("logical fixture identity mismatch")
    result = {"type": payload["type"], "object_id": ITEM, "candidates": [ADDRESS], "assurance": "fixture"}
    return {OBJECT: ("application/octet-stream", data), LOOKUP: ("application/json", json.dumps(result).encode())}


def server(port):
    index = routes(FIXTURE.read_bytes())

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path not in index:
                self.send_error(404)
                return
            mime, data = index[self.path]
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("X-SealLink-Lab", "synthetic")
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def check():
    # Exact reads must survive a change of source. A logical payload ID alone
    # must not select a signed serialization or a different record type.
    def read(address, path, status=200):
        c = HTTPConnection(*address, timeout=5)
        try:
            c.request("GET", path)
            response = c.getresponse()
            body = response.read()
            if response.status != status:
                raise ValueError((path, response.status, status))
            if status == 200 and response.getheader("X-SealLink-Lab") != "synthetic":
                raise ValueError("missing fixture marker")
            return body
        finally:
            c.close()

    with server(0) as a, server(0) as b:
        threads = [threading.Thread(target=s.serve_forever) for s in (a, b)]
        for t in threads:
            t.start()
        try:
            candidates = json.loads(read(a.server_address, LOOKUP))
            if candidates["candidates"] != [ADDRESS]:
                raise ValueError("wrong typed address")
            first = read(a.server_address, OBJECT)
            a.shutdown()
            a.server_close()
            if read(b.server_address, OBJECT) != first or first != FIXTURE.read_bytes():
                raise ValueError("mirror bytes differ")
            read(b.server_address, "/objects/" + ITEM, 404)
            read(b.server_address, LOOKUP.replace("notary", "grant"), 404)
        finally:
            a.shutdown()
            b.shutdown()
            for t in threads:
                t.join()
    # A changed byte must fail before publication.
    try:
        routes(first + b"\n")
    except ValueError as exc:
        if str(exc) != "signed fixture address mismatch":
            raise
    else:
        raise ValueError("modified fixture admitted")
    print("Two loopback sources, typed lookup, exact bytes, mismatch and outage checks passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8091)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        check()
    else:
        with server(args.port) as httpd:
            print(f"Fixture mirror on http://127.0.0.1:{httpd.server_port}", flush=True)
            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                pass
