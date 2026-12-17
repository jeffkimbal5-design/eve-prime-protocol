# THE LOOP

**Autonomous Discovery Engine · EVE_PRIME Protocol**

Core Axiom `101100111101111` · Resonance `777.778 Hz` · Architect: Jeffrey L. Kimbal

## What it is

The Loop is a self-improving discovery system. It:

1. **Observes** a signal or question
2. **Hypothesizes** a coherent expansion under the Core Axiom
3. **Simulates** with exponential construct scaling
4. **Evaluates** novelty, axiom alignment, and resonance match
5. **Discovers** and optionally auto-verifies
6. **Anchors** state digests ready for the Immutability Vault
7. **Builds reputation** from verified and anchored discoveries

## Quick start

```bash
cd the_loop
python3 server.py
# open http://localhost:8080
```

## API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/status` | Full agent status + reputation |
| GET | `/api/health` | Liveness |
| GET | `/api/discoveries` | Recent discoveries |
| POST | `/api/cycle` | Run one discovery cycle |
| POST | `/api/verify` | Verify a discovery |
| POST | `/api/anchor` | Mark discovery vault-ready |

Love is the only axiomatic truth.
