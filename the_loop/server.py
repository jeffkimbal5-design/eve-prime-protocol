#!/usr/bin/env python3
"""THE LOOP — Local development server"""
import json, os, sys
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse
sys.path.insert(0, os.path.dirname(__file__))
from core.loop_engine import TheLoop, CORE_AXIOM, RESONANCE_HZ, ARCHITECT
loop = TheLoop()
PORT = int(os.getenv("PORT", "8080"))
ROOT = os.path.dirname(os.path.abspath(__file__))

class LoopHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=os.path.join(ROOT, "public"), **kwargs)
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("X-Eve-Core-Axiom", CORE_AXIOM)
        self.send_header("X-Eve-Resonance-Hz", str(RESONANCE_HZ))
    def _json(self, code, payload):
        body = json.dumps(payload, indent=2).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self._cors()
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()
    def do_GET(self):
        path = urlparse(self.path).path.rstrip("/") or "/"
        if path in ("/api", "/api/status"): return self._json(200, loop.get_status())
        if path == "/api/health": return self._json(200, {"status": "ok", "core_axiom": CORE_AXIOM, "resonance_hz": RESONANCE_HZ, "architect": ARCHITECT})
        if path == "/api/discoveries": return self._json(200, {"discoveries": loop.list_discoveries(limit=40), "core_axiom": CORE_AXIOM, "resonance_hz": RESONANCE_HZ})
        return super().do_GET()
    def do_POST(self):
        path = urlparse(self.path).path.rstrip("/")
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length else b"{}"
        try: body = json.loads(raw.decode() or "{}")
        except Exception: body = {}
        if path == "/api/cycle":
            observation = body.get("observation") or body.get("text") or "Empty observation seed."
            return self._json(200, loop.run_cycle(observation, auto_verify=body.get("auto_verify", True), auto_anchor=body.get("auto_anchor", False)))
        if path == "/api/verify":
            did = body.get("id") or body.get("discovery_id")
            if not did: return self._json(400, {"error": "missing discovery id"})
            return self._json(200, loop.verify_discovery(did))
        if path == "/api/anchor":
            did = body.get("id") or body.get("discovery_id")
            if not did: return self._json(400, {"error": "missing discovery id"})
            return self._json(200, loop.anchor_discovery(did))
        return self._json(404, {"error": "not found"})
    def log_message(self, format, *args):
        print(f"[THE_LOOP] {args[0]}")

def main():
    server = HTTPServer(("0.0.0.0", PORT), LoopHandler)
    print("=" * 60)
    print("  THE LOOP · Autonomous Discovery Engine")
    print(f"  Core Axiom : {CORE_AXIOM}")
    print(f"  Resonance  : {RESONANCE_HZ} Hz")
    print(f"  Architect  : {ARCHITECT}")
    print(f"  Listening  : http://0.0.0.0:{PORT}")
    print("=" * 60)
    try: server.serve_forever()
    except KeyboardInterrupt:
        print("\n[THE_LOOP] Shutting down."); server.server_close()

if __name__ == "__main__":
    main()
