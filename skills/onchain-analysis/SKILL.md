---
name: onchain-analysis
description: Trace and decode on-chain activity for an address or transaction
version: 1.0.0
author: Rafael Escrich
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [ethereum, evm, onchain, forensics, web3]
    category: web3
    requires_toolsets: [terminal]
    config:
      - key: onchain.rpc_url
        description: Default EVM JSON-RPC endpoint
        default: "https://eth.llamarpc.com"
        prompt: "Default RPC URL for on-chain queries"
required_environment_variables:
  - name: ETHERSCAN_API_KEY
    prompt: Etherscan API key
    help: Get a free key at https://etherscan.io/apis
    required_for: label/ABI lookups (RPC-only queries work without it)
---

# On-Chain Analysis

Investigate an EVM address or transaction: balances, token holdings, contract
identity, and decoded call data. Works RPC-only; Etherscan key adds labels/ABIs.

## When to Use

- User asks to "look up", "trace", "analyze", or "decode" a wallet, contract, or tx hash.
- Identifying what a contract is, who deployed it, and what a transaction did.
- Following fund flows (e.g. after an exploit or for due diligence).

## Quick Reference

```bash
# Foundry cast — the workhorse (install: foundryup)
export ETH_RPC_URL="${onchain.rpc_url}"

cast balance <address> --ether                 # native balance
cast code <address>                            # 0x => EOA, else contract
cast call <token> "balanceOf(address)(uint256)" <holder>
cast 4byte-decode <calldata>                   # decode a function call
cast tx <txhash>                               # raw tx
cast receipt <txhash>                          # logs + status
cast run <txhash> --quick                      # trace execution
cast storage <address> <slot>                  # read storage slot

# Etherscan API (needs ETHERSCAN_API_KEY)
curl "https://api.etherscan.io/api?module=contract&action=getabi&address=<addr>&apikey=$ETHERSCAN_API_KEY"
```

## Procedure

1. **Classify the target**: EOA vs contract (`cast code` — `0x` means EOA). For a contract, get creation tx and deployer.
2. **State snapshot**: native balance + top ERC-20 balances (`balanceOf`). For known tokens (USDC, WETH, USDT) call directly; otherwise pull from token-transfer logs.
3. **Identity**: if verified, fetch ABI + contract name from Etherscan. Note if it's a known proxy (EIP-1967 impl slot: `cast storage <addr> 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc`).
4. **Decode activity**: for a tx, `cast receipt` for status/logs, `cast run` for the call trace. Decode calldata with the ABI (or `cast 4byte-decode` for the selector). Decode event logs to human-readable transfers/swaps.
5. **Fund flow** (if tracing): follow value in/out via Transfer events, one hop at a time. Flag interactions with mixers, bridges, or known CEX deposit addresses (label via Etherscan).
6. **Report**: concise summary — what the address is, notable holdings, and a plain-English narrative of the transaction(s).

## Pitfalls

- Public RPCs rate-limit and may not support trace methods; prefer an archive/trace-capable RPC for `cast run`.
- Proxy contracts: the verified ABI may be the proxy, not the implementation — resolve impl address first, then decode.
- Non-standard ERC-20s (fee-on-transfer, rebasing) make naive balance math wrong.
- Chain matters: confirm you're on the right chain (mainnet vs L2) — same address, different state.

## Verification

- Target correctly classified (EOA/contract) and, if contract, identity resolved or explicitly marked unverified.
- Every reported transfer/swap is backed by a decoded log, not inferred.
- Numbers are scaled by the correct token decimals (state the decimals used).
