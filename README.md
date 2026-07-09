# Hermes Web3 Skills

Skills cripto/web3 para o [Hermes Agent](https://github.com/NousResearch/hermes-agent) (Nous Research), no formato `SKILL.md` do padrão aberto [agentskills.io](https://agentskills.io).

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)

| Skill | O que faz |
| --- | --- |
| [`solidity-audit`](skills/solidity-audit/SKILL.md) | Auditoria de smart contracts Solidity — reentrância, access control, oráculos, PoC com Foundry |
| [`onchain-analysis`](skills/onchain-analysis/SKILL.md) | Rastrear e decodificar atividade on-chain de um endereço/tx (`cast` + Etherscan) |
| [`defi-monitor`](skills/defi-monitor/SKILL.md) | Monitorar health factor / preço de posições DeFi e alertar via cron |

## Estrutura

```
skills/
├── solidity-audit/SKILL.md
├── onchain-analysis/SKILL.md
└── defi-monitor/SKILL.md
scripts/validate_skills.py   # valida o formato das skills
skills.sh.json               # agrupamento por categoria (Skills Hub)
```

## Instalar

### Opção A — como tap do Hermes (recomendado)

```bash
hermes skills tap add rafaelescrich/hermes-web3-skills
hermes skills search solidity
hermes skills install rafaelescrich/hermes-web3-skills/solidity-audit
hermes skills install rafaelescrich/hermes-web3-skills/onchain-analysis
hermes skills install rafaelescrich/hermes-web3-skills/defi-monitor
```

### Opção B — instalar uma skill direto do GitHub (sem adicionar o tap)

```bash
hermes skills install rafaelescrich/hermes-web3-skills/solidity-audit
```

### Opção C — cópia manual (dev local)

```bash
git clone https://github.com/rafaelescrich/hermes-web3-skills
cp -r hermes-web3-skills/skills/* ~/.hermes/skills/web3/
```

Cada skill vira um slash command automaticamente:

```
/solidity-audit  audita ./src/Vault.sol
/onchain-analysis  decodifica a tx 0x9f... e segue os fundos
/defi-monitor  checa minha posição na Aave 0xabc...
```

## Requisitos

- **Foundry** (`cast`, `forge`) — `curl -L https://foundry.paradigm.xyz | bash && foundryup`
- **Slither** (para `solidity-audit`) — `pip install slither-analyzer`
- **ETHERSCAN_API_KEY** (opcional) para labels/ABIs em `onchain-analysis`

## Testar / validar

Validação de formato (frontmatter, nomes, seções, cercas de código):

```bash
pip install pyyaml
python3 scripts/validate_skills.py
```

Teste funcional (na sua máquina, com Foundry instalado):

```bash
# onchain-analysis — classificar um endereço
export ETH_RPC_URL="https://eth.llamarpc.com"
cast code 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48   # USDC → deve retornar bytecode

# solidity-audit — smoke test do toolchain
forge --version && slither --version

# defi-monitor — ler health factor na Aave v3 mainnet
cast call 0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2 \
  "getUserAccountData(address)(uint256,uint256,uint256,uint256,uint256,uint256)" <seu_endereco>
```

Depois, o teste de ponta a ponta é rodar cada slash command dentro do Hermes e conferir que o agente segue o Procedure da skill.

## Segurança

As skills executam ferramentas locais (`cast`, `forge`, `slither`, `curl`). Revise antes de rodar em ambientes sensíveis. Nenhuma skill escreve chaves em disco; `ETHERSCAN_API_KEY` é lido do ambiente. Divulgação responsável de vulnerabilidades: abra uma issue sem detalhes sensíveis e combine um canal privado.

## Licença

MIT © 2026 Rafael Escrich
