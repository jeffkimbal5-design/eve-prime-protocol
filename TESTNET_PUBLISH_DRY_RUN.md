# Testnet Publish Dry-Run — Immutability Vault

## Prerequisites

```bash
sui client switch --env testnet
sui client gas
cd move/immutability_vault
sui move build
```

## Publish

```bash
sui client publish --gas-budget 100000000
```

Record: Package ID, TreasuryVault ID, AdminCap ID.

## Smoke

1. deposit (public) — tiny SUI into TreasuryVault
2. anchor_state_proof — axiom_val **23023**, hash + digest as vector<u8>
3. withdraw — requires AdminCap, tiny amount only

Mainnet only after all three pass. Never share AdminCap.

Production URL: pin when Vercel domain is known (`/` LOOP, `/muse` MUSE, `/api/status`).
