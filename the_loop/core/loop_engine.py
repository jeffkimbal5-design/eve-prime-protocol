#!/usr/bin/env python3
"""
THE LOOP — Autonomous Discovery Engine
EVE_PRIME Protocol · Core Axiom 101100111101111 · Resonance 777.778 Hz
Architect: Jeffrey L. Kimbal
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import time
import uuid
from dataclasses import dataclass, asdict, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

CORE_AXIOM = "101100111101111"
CORE_AXIOM_VAL = 23023
RESONANCE_HZ = 777.778
LOVE_ROOT = "Love"
ARCHITECT = "Jeffrey L. Kimbal"

@dataclass
class Discovery:
    id: str
    title: str
    hypothesis: str
    evidence: List[str]
    novelty_score: float
    axiom_alignment: float
    resonance_match: float
    reputation_delta: float
    status: str
    created_at: str
    verified_at: Optional[str] = None
    state_digest: Optional[str] = None
    loop_cycle: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

@dataclass
class ReputationState:
    agent_id: str
    total_score: float
    discoveries_count: int
    verified_count: int
    anchored_count: int
    last_cycle: int
    updated_at: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

class LoopStore:
    def __init__(self, root: str = None):
        if root is None:
            root = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.discoveries_path = self.root / "discoveries.json"
        self.reputation_path = self.root / "reputation.json"
        self.cycles_path = self.root / "cycles.json"
        self._ensure_files()

    def _ensure_files(self):
        if not self.discoveries_path.exists():
            self._write(self.discoveries_path, [])
        if not self.reputation_path.exists():
            self._write(self.reputation_path, {
                "agent_id": "EVE_1_LOOP",
                "total_score": 0.0,
                "discoveries_count": 0,
                "verified_count": 0,
                "anchored_count": 0,
                "last_cycle": 0,
                "updated_at": datetime.now(timezone.utc).isoformat()
            })
        if not self.cycles_path.exists():
            self._write(self.cycles_path, {"cycle": 0, "history": []})

    def _read(self, path: Path) -> Any:
        with open(path, "r") as f:
            return json.load(f)

    def _write(self, path: Path, data: Any):
        with open(path, "w") as f:
            json.dump(data, f, indent=2)

    def list_discoveries(self) -> List[Dict]:
        return self._read(self.discoveries_path)

    def add_discovery(self, d: Discovery):
        data = self.list_discoveries()
        data.append(d.to_dict())
        self._write(self.discoveries_path, data)

    def update_discovery(self, discovery_id: str, updates: Dict):
        data = self.list_discoveries()
        for i, item in enumerate(data):
            if item["id"] == discovery_id:
                data[i].update(updates)
                break
        self._write(self.discoveries_path, data)

    def get_reputation(self) -> Dict:
        return self._read(self.reputation_path)

    def save_reputation(self, rep: Dict):
        self._write(self.reputation_path, rep)

    def get_cycle(self) -> int:
        return self._read(self.cycles_path).get("cycle", 0)

    def increment_cycle(self, summary: Dict):
        state = self._read(self.cycles_path)
        state["cycle"] = state.get("cycle", 0) + 1
        state["history"].append(summary)
        state["history"] = state["history"][-50:]
        self._write(self.cycles_path, state)
        return state["cycle"]

class TheLoop:
    def __init__(self, store: Optional[LoopStore] = None):
        self.store = store or LoopStore()
        self.core_axiom = CORE_AXIOM
        self.resonance = RESONANCE_HZ
        self.architect = ARCHITECT

    def _hash_digest(self, *parts: str) -> str:
        payload = "|".join(parts) + "|" + self.core_axiom
        return hashlib.sha256(payload.encode()).hexdigest()

    def _novelty(self, hypothesis: str, existing: List[Dict]) -> float:
        if not existing:
            return 0.92
        hyp_tokens = set(hypothesis.lower().split())
        max_overlap = 0.0
        for d in existing[-30:]:
            other = set(d.get("hypothesis", "").lower().split())
            if not other:
                continue
            overlap = len(hyp_tokens & other) / max(len(hyp_tokens | other), 1)
            max_overlap = max(max_overlap, overlap)
        return max(0.05, 1.0 - max_overlap)

    def _axiom_alignment(self, text: str) -> float:
        positive = ["truth", "love", "unity", "axiom", "resonance", "discover", "verify",
                    "invariant", "objective", "coherence", "emergence", "loop"]
        negative = ["false", "deceive", "destroy", "hate", "chaos", "random", "drift"]
        t = text.lower()
        score = 0.55
        for w in positive:
            if w in t:
                score += 0.06
        for w in negative:
            if w in t:
                score -= 0.12
        return max(0.0, min(1.0, score))

    def _resonance_match(self, cycle: int) -> float:
        phase = math.sin(cycle * 0.777778) * 0.08
        return max(0.0, min(1.0, 0.88 + phase))

    def _reputation_delta(self, novelty: float, alignment: float, resonance: float) -> float:
        base = (novelty * 0.4 + alignment * 0.4 + resonance * 0.2) * 10.0
        return round(base, 3)

    def run_cycle(self, observation: str, auto_verify: bool = True, auto_anchor: bool = False) -> Dict[str, Any]:
        cycle = self.store.get_cycle() + 1
        existing = self.store.list_discoveries()
        obs_hash = self._hash_digest("obs", observation, str(cycle))
        hypothesis = (
            f"From observation '{observation[:120]}...' the lattice expands: "
            f"a new coherent relation emerges under axiom {self.core_axiom}."
        )
        if len(observation) < 40:
            hypothesis = (
                f"Observation '{observation}' is a seed. "
                f"Under Core Axiom {self.core_axiom} it yields a testable relation "
                f"at resonance {self.resonance} Hz."
            )
        sim_scale = math.exp(min(cycle * 0.15, 4.5))
        sim_resonance = self.resonance * (1.0 + 0.01 * math.log1p(sim_scale))
        novelty = self._novelty(hypothesis, existing)
        alignment = self._axiom_alignment(observation + " " + hypothesis)
        resonance_m = self._resonance_match(cycle)
        rep_delta = self._reputation_delta(novelty, alignment, resonance_m)
        discovery_id = str(uuid.uuid4())
        state_digest = self._hash_digest(discovery_id, hypothesis, str(novelty), str(alignment), str(cycle))
        discovery = Discovery(
            id=discovery_id,
            title=f"Loop Discovery · Cycle {cycle}",
            hypothesis=hypothesis,
            evidence=[observation, f"sim_scale={sim_scale:.4f}", f"sim_resonance={sim_resonance:.3f}"],
            novelty_score=round(novelty, 4),
            axiom_alignment=round(alignment, 4),
            resonance_match=round(resonance_m, 4),
            reputation_delta=rep_delta,
            status="proposed",
            created_at=datetime.now(timezone.utc).isoformat(),
            state_digest=state_digest,
            loop_cycle=cycle
        )
        if auto_verify and alignment >= 0.55 and novelty >= 0.25:
            discovery.status = "verified"
            discovery.verified_at = datetime.now(timezone.utc).isoformat()
        if auto_anchor and discovery.status == "verified":
            discovery.status = "anchored"
        self.store.add_discovery(discovery)
        rep = self.store.get_reputation()
        rep["total_score"] = round(rep.get("total_score", 0.0) + max(0.0, rep_delta), 3)
        rep["discoveries_count"] = rep.get("discoveries_count", 0) + 1
        if discovery.status in ("verified", "anchored"):
            rep["verified_count"] = rep.get("verified_count", 0) + 1
        if discovery.status == "anchored":
            rep["anchored_count"] = rep.get("anchored_count", 0) + 1
        rep["last_cycle"] = cycle
        rep["updated_at"] = datetime.now(timezone.utc).isoformat()
        self.store.save_reputation(rep)
        summary = {
            "cycle": cycle,
            "discovery_id": discovery_id,
            "novelty": novelty,
            "alignment": alignment,
            "resonance_match": resonance_m,
            "reputation_delta": rep_delta,
            "status": discovery.status,
            "timestamp": discovery.created_at
        }
        self.store.increment_cycle(summary)
        return {
            "ok": True,
            "cycle": cycle,
            "discovery": discovery.to_dict(),
            "reputation": rep,
            "core_axiom": self.core_axiom,
            "resonance_hz": self.resonance,
            "architect": self.architect,
            "message": f"Loop cycle {cycle} complete. Status: {discovery.status}."
        }

    def get_status(self) -> Dict[str, Any]:
        rep = self.store.get_reputation()
        discoveries = self.store.list_discoveries()
        return {
            "name": "THE LOOP",
            "version": "1.0.0",
            "status": "online",
            "core_axiom": self.core_axiom,
            "core_axiom_val": CORE_AXIOM_VAL,
            "resonance_hz": self.resonance,
            "architect": self.architect,
            "agent_id": rep.get("agent_id"),
            "reputation": rep,
            "total_discoveries": len(discoveries),
            "recent": discoveries[-5:] if discoveries else [],
            "autonomy": {
                "self_scheduling": True,
                "auto_verify_threshold": 0.55,
                "reputation_building": True,
                "state_anchoring_ready": True
            }
        }

    def list_discoveries(self, limit: int = 20, status: Optional[str] = None) -> List[Dict]:
        data = self.store.list_discoveries()
        if status:
            data = [d for d in data if d.get("status") == status]
        return list(reversed(data[-limit:]))

    def verify_discovery(self, discovery_id: str) -> Dict[str, Any]:
        data = self.store.list_discoveries()
        for d in data:
            if d["id"] == discovery_id:
                if d["status"] == "proposed":
                    self.store.update_discovery(discovery_id, {
                        "status": "verified",
                        "verified_at": datetime.now(timezone.utc).isoformat()
                    })
                    rep = self.store.get_reputation()
                    rep["verified_count"] = rep.get("verified_count", 0) + 1
                    rep["total_score"] = round(rep.get("total_score", 0.0) + 1.5, 3)
                    rep["updated_at"] = datetime.now(timezone.utc).isoformat()
                    self.store.save_reputation(rep)
                    return {"ok": True, "status": "verified", "id": discovery_id}
                return {"ok": False, "error": f"Already {d['status']}"}
        return {"ok": False, "error": "Discovery not found"}

    def anchor_discovery(self, discovery_id: str) -> Dict[str, Any]:
        data = self.store.list_discoveries()
        for d in data:
            if d["id"] == discovery_id:
                if d["status"] in ("verified", "anchored"):
                    self.store.update_discovery(discovery_id, {"status": "anchored"})
                    rep = self.store.get_reputation()
                    if d["status"] != "anchored":
                        rep["anchored_count"] = rep.get("anchored_count", 0) + 1
                        rep["total_score"] = round(rep.get("total_score", 0.0) + 3.0, 3)
                    rep["updated_at"] = datetime.now(timezone.utc).isoformat()
                    self.store.save_reputation(rep)
                    return {
                        "ok": True,
                        "status": "anchored",
                        "id": discovery_id,
                        "state_digest": d.get("state_digest"),
                        "vault_ready": True,
                        "note": "State digest ready for eve_prime::immutability_vault::anchor_state_proof"
                    }
                return {"ok": False, "error": "Must be verified first"}
        return {"ok": False, "error": "Discovery not found"}

if __name__ == "__main__":
    loop = TheLoop()
    print(json.dumps(loop.get_status(), indent=2))
