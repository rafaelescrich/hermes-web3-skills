# Hermes / David Agent Skills

Skills no formato `SKILL.md` do padrão aberto [agentskills.io](https://agentskills.io), instaláveis no [Hermes Agent](https://github.com/NousResearch/hermes-agent) e no [David](https://github.com/rafaelescrich/david) via o mesmo modelo de **tap** GitHub.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)

| Skill | O que faz |
| --- | --- |
| [`solidity-audit`](skills/solidity-audit/SKILL.md) | Auditoria de smart contracts Solidity — reentrância, access control, oráculos, PoC com Foundry |
| [`onchain-analysis`](skills/onchain-analysis/SKILL.md) | Rastrear e decodificar atividade on-chain de um endereço/tx (`cast` + Etherscan) |
| [`defi-monitor`](skills/defi-monitor/SKILL.md) | Monitorar health factor / preço de posições DeFi e alertar via cron |
| [`fundraising-advisor`](skills/fundraising-advisor/SKILL.md) | Função completa de fundraising — 40 playbooks de VC, deck, outreach, meeting e diligence |

## Estrutura

```
skills/
├── solidity-audit/SKILL.md
├── onchain-analysis/SKILL.md
├── defi-monitor/SKILL.md
└── fundraising-advisor/
    ├── SKILL.md
    └── references/          # narrative, deck, outreach, …
scripts/validate_skills.py   # valida o formato das skills
skills.sh.json               # agrupamento por categoria (Skills Hub / skills.sh)
```

## Instalar no Hermes

### Opção A — como tap (recomendado)

```bash
hermes skills tap add rafaelescrich/hermes-web3-skills
hermes skills search fundraising
hermes skills install rafaelescrich/hermes-web3-skills/fundraising-advisor
hermes skills install rafaelescrich/hermes-web3-skills/solidity-audit
```

### Opção B — instalar direto do GitHub (sem tap)

```bash
hermes skills install rafaelescrich/hermes-web3-skills/fundraising-advisor
```

### Opção C — cópia manual

```bash
git clone https://github.com/rafaelescrich/hermes-web3-skills
cp -r hermes-web3-skills/skills/fundraising-advisor ~/.hermes/skills/
cp -r hermes-web3-skills/skills/solidity-audit ~/.hermes/skills/web3/
```

## Instalar no David

David usa o mesmo identificador Hermes (`owner/repo/skill`) e o mesmo arquivo de taps:

```bash
david skills tap add rafaelescrich/hermes-web3-skills
david skills install rafaelescrich/hermes-web3-skills/fundraising-advisor --global
david skills list
```

Ou clone direto:

```bash
david skills install https://github.com/rafaelescrich/hermes-web3-skills.git --global
```

## Slash commands (Hermes)

```
/fundraising-advisor  review my seed deck and tell me if a partner would reply
/solidity-audit       audita ./src/Vault.sol
/onchain-analysis     decodifica a tx 0x9f... e segue os fundos
/defi-monitor         checa minha posição na Aave 0xabc...
```

## Requisitos (skills Web3)

- **Foundry** (`cast`, `forge`) — `curl -L https://foundry.paradigm.xyz | bash && foundryup`
- **Slither** (para `solidity-audit`) — `pip install slither-analyzer`
- **ETHERSCAN_API_KEY** (opcional) para labels/ABIs em `onchain-analysis`

`fundraising-advisor` é instruction-only (sem shell/tool obrigatório).

## Testar / validar

```bash
pip install pyyaml
python3 scripts/validate_skills.py
```

## Segurança

As skills Web3 executam ferramentas locais (`cast`, `forge`, `slither`, `curl`). Revise antes de rodar em ambientes sensíveis. Divulgação responsável: abra uma issue sem detalhes sensíveis.

## Licença

MIT © 2026 Rafael Escrich
