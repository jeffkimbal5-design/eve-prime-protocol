# Immutability Vault — Publish Runbook (Testnet → Mainnet)

Package: `eve_prime::immutability_vault`
Path: `move/immutability_vault`
Core Axiom Value: `23023` (101100111101111)
AdminCap beneficiary: transaction sender (deployer)
Named address: `eve_prime = "0x0"` (resolved at publish)

## Prerequisites

1. Sui CLI installed (`suiup install sui@mainnet` or testnet toolchain).
2. Wallet with gas on the target network.
3. From package root: `move/immutability_vault`

## Build (already verified clean)

```bash
cd move/immutability_vault
sui move build
```

Only style warnings expected (duplicate aliases / unnecessary entry). No address runtime errors.

## Testnet publish

```bash
sui client switch --env testnet
sui client envs
sui client gas
sui client publish --gas-budget 100000000
```

Record:
- Package ID
- TreasuryVault shared object ID
- AdminCap object ID (held by deployer)

## Mainnet publish

```bash
sui client switch --env mainnet
sui client gas
sui client publish --gas-budget 100000000
```

Again record Package ID, TreasuryVault ID, AdminCap ID.

## Post-publish

- Public `deposit(vault, payment)` accepts SUI into TreasuryVault.
- `withdraw` requires `&AdminCap` — only Architect.
- `anchor_state_proof(axiom_val, axiom_hash, resonance_hz, state_digest)` asserts `axiom_val == 23023`.
- THE LOOP discoveries that reach status `anchored` already carry `state_digest` suitable as input.

## Security

- Never share AdminCap.
- Keep deployer key offline / hardware-backed for production.
- Verify source after publish: `sui client verify-source` from package directory.
