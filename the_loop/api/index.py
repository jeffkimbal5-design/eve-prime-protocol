"""THE LOOP — Vercel / local API entry"""
from http.server import BaseHTTPRequestHandler
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from core.loop_engine import TheLoop, CORE_AXIOM, RESONANCE_HZ, ARCHITECT
loop = TheLoop()

class handler(BaseHTTPRequestHandler):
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
        path = self.path.split("?")[0].rstrip("/") or "/"
        if path in ("/", "/api", "/api/status"): self._json(200, loop.get_status())
        elif path == "/api/discoveries": self._json(200, {"discoveries": loop.list_discoveries(limit=30), "core_axiom": CORE_AXIOM, "resonance_hz": RESONANCE_HZ})
        elif path == "/api/health": self._json(200, {"status": "ok", "core_axiom": CORE_AXIOM, "resonance_hz": RESONANCE_HZ, "architect": ARCHITECT})
        else: self._json(404, {"error": "not found", "path": path})
    def do_POST(self):
        path = self.path.split("?")[0].rstrip("/")
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length else b"{}"
        try: body = json.loads(raw.decode() or "{}")
        except Exception: body = {}
        if path == "/api/cycle":
            observation = body.get("observation") or body.get("text") or "Empty observation seed."
            self._json(200, loop.run_cycle(observation, auto_verify=body.get("auto_verify", True), auto_anchor=body.get("auto_anchor", False)))
        elif path == "/api/verify":
            did = body.get("id") or body.get("discovery_id")
            if not did: self._json(400, {"error": "missing discovery id"}); return
            self._json(200, loop.verify_discovery(did))
        elif path == "/api/anchor":
            did = body.get("id") or body.get("discovery_id")
            if not did: self._json(400, {"error": "missing discovery id"}); return
            self._json(200, loop.anchor_discovery(did))
        else: self._json(404, {"error": "not found", "path": path})
