---
name: defi-monitor
description: Monitor a DeFi position and alert on health or price thresholds
version: 1.0.0
author: Rafael Escrich
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [defi, monitoring, alerts, web3, cron]
    category: web3
    requires_toolsets: [terminal]
    config:
      - key: defimonitor.rpc_url
        description: EVM JSON-RPC endpoint for reads
        default: "https://eth.llamarpc.com"
        prompt: "RPC URL for DeFi reads"
      - key: defimonitor.health_floor
        description: Alert when Aave/Compound health factor drops below this
        default: "1.5"
        prompt: "Health factor alert floor"
---

# DeFi Monitor

Read a DeFi position (lending health factor, LP value, token price) and raise
an alert when it crosses a threshold. Designed to run under Hermes `cron` and
deliver alerts to your messaging platform.

## When to Use

- User asks to "watch", "monitor", or "alert me" about a lending position, LP, or token price.
- Setting up a recurring health-factor or liquidation-risk check.
- One-off "is my position safe right now?" query.

## Quick Reference

```bash
export ETH_RPC_URL="${defimonitor.rpc_url}"

# Aave v3 health factor (last value in the tuple, 1e18-scaled)
cast call <POOL> "getUserAccountData(address)(uint256,uint256,uint256,uint256,uint256,uint256)" <user>

# Chainlink spot price (answer, scaled by decimals())
cast call <FEED> "latestRoundData()(uint80,int256,uint256,uint256,uint80)"
cast call <FEED> "decimals()(uint8)"

# DefiLlama (no key) — protocol TVL / prices
curl "https://coins.llama.fi/prices/current/ethereum:<tokenAddr>"
```

Aave v3 mainnet Pool: `0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2`

## Procedure

1. **Read position**: for Aave/Compound, call `getUserAccountData`; the 6th return value is the health factor (divide by 1e18). For an LP, read reserves + LP-token supply and compute share value. For a plain holding, read balance × Chainlink price.
2. **Normalize**: apply correct decimals for every value. Health factor of `type(uint256).max` means no borrows (infinite HF) — treat as safe.
3. **Evaluate thresholds**: compare HF against `defimonitor.health_floor` (default 1.5); compare price against any user-set bounds. Classify: OK / WARN / CRITICAL.
4. **Alert**: only emit output when a threshold is crossed (for cron, silence is good). Message: position, current value, threshold, and suggested action (e.g. "HF 1.32 < 1.5 — add collateral or repay").
5. **Recurring setup**: to make it periodic, register a Hermes cron job that runs this skill, e.g. `hermes cron add "*/30 * * * *" --skill defi-monitor -q "check my Aave position 0x..."` and attach the target address(es).

## Pitfalls

- Health factor is 1e18-scaled — forgetting to divide reports absurd numbers.
- Chainlink feeds have different `decimals()` (8 for USD pairs, 18 for ETH pairs) — always read it, don't assume.
- Spot price from a single DEX pool is manipulable; prefer Chainlink or a TWAP for alerts you act on.
- For cron, make the "all clear" path produce no message, or you'll spam yourself every interval.

## Verification

- HF and prices scaled by the correct decimals (print raw + scaled once when debugging).
- Alert fires in a forced test (temporarily set `health_floor` above current HF and confirm a CRITICAL message).
- On a healthy position with alerts unset, the skill produces no noise.
