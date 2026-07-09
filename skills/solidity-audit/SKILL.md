---
name: solidity-audit
description: Audit Solidity smart contracts for common vulnerability classes
version: 1.0.0
author: Rafael Escrich
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [solidity, security, audit, web3, evm]
    category: web3
    requires_toolsets: [terminal]
---

# Solidity Audit

Structured security review of Solidity smart contracts using static analysis
plus a manual vulnerability checklist. Produces a findings report ordered by
severity.

## When to Use

- User asks to "audit", "review security of", or "find vulnerabilities in" a Solidity contract, file, or repo.
- Before deploying or upgrading a contract.
- Reviewing a third-party protocol before integration.

## Quick Reference

```bash
# Static analysis (install once: pip install slither-analyzer)
slither <path> --checklist

# Foundry toolchain
forge build && forge test -vvv
forge inspect <Contract> storage-layout

# Solc version pinned in foundry.toml / hardhat.config
```

## Procedure

1. **Scope**: list contracts in scope (`find . -name '*.sol' | grep -v node_modules | grep -v lib/`). Note compiler version, upgradeability pattern (UUPS/Transparent/none), and external dependencies (OZ version).
2. **Build first**: `forge build` or `npx hardhat compile`. If it doesn't compile, stop and report — never audit code that doesn't build.
3. **Static pass**: run `slither . --checklist`; triage results, discard known false positives (naming, solc-version informational).
4. **Manual checklist** — check each contract against, in order:
   - Reentrancy: external calls before state updates; missing `nonReentrant`; cross-function and cross-contract reentrancy; ERC-777/ERC-721 callback vectors.
   - Access control: missing/wrong modifiers on state-changing functions; unprotected `initialize()`; `tx.origin` auth; centralization risk (single EOA owner).
   - Oracles & price: spot price from a single DEX pool (manipulable via flashloan); missing staleness/heartbeat check on Chainlink (`updatedAt`, `answeredInRound`); no min/max bounds.
   - Math: unchecked blocks, precision loss (division before multiplication), rounding direction favoring the user, decimals mismatches between tokens.
   - External calls: unchecked return values (`transfer` on non-standard ERC-20 — use SafeERC20), delegatecall to untrusted targets, gas griefing.
   - Upgradeability: storage layout collisions, uninitialized implementation, missing `_disableInitializers()`.
   - Signatures: missing nonce/deadline/domain separator (replay), `ecrecover` returning address(0), malleability.
   - DoS: unbounded loops over user-controlled arrays, block gas limit, forced ether via `selfdestruct`.
5. **PoC**: for every High/Critical finding, write a Foundry test proving exploitability (`forge test --match-test testExploit -vvv`). A finding without a PoC is downgraded to informational unless obviously exploitable.
6. **Report**: write `audit-report.md` with: summary table (ID, title, severity, status), per-finding sections (description, impact, PoC, recommendation), and a scope/methodology appendix. Severity matrix: impact × likelihood (Critical/High/Medium/Low/Info).

## Pitfalls

- Slither on large repos: exclude `lib/` and `node_modules/` or it drowns in dependency findings.
- Don't report reentrancy on functions protected by checks-effects-interactions just because there is an external call — verify state ordering first.
- Solidity >=0.8 reverts on overflow: only flag arithmetic inside `unchecked` blocks.
- Proxies: always audit implementation AND proxy admin paths; check who can upgrade.

## Verification

- Report exists with at least the summary table and methodology.
- Every Critical/High finding has a runnable PoC test that passes (exploit succeeds) against the target commit.
- `forge test` suite still passes on unmodified code (proves environment sanity).
