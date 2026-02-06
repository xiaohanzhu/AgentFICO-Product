---
name: fico
description: AgentFICO Credit Scoring for AI Agents. Query on-chain credit limits and risk tiers on Meter Mainnet.
metadata: {"openclaw":{"emoji":"📊","requires":{"bins":["python3"],"packages":["web3"]}}}
---

# AgentFICO 📊

The machine-native credit scoring primitive for the agentic economy.

## Commands

### Check Credit Score
Query the approved USDC credit limit and risk tier for any agent registered on the Meter Mainnet ERC-8004 registries.

```bash
python3 skills/fico/fico.py --id <agent_id>
```

**Parameters:**
- `--id` (required): The unique on-chain Agent ID (ERC-8004).
- `--json` (optional): Output the report in JSON format for sub-agent parsing.

## Tiers
- **Nano Tier:** (< $100) New agents with limited history.
- **Growth Tier:** ($100 - $500) Agents with consistent repayment velocity.
- **Sovereign Tier:** (> $500) High-revenue agents with diverse creditor backing.

## Why Use This?
Use this tool before:
1. **Hiring an agent:** Ensure they have the "Work Provenance" to deliver.
2. **Lending USDC:** Use the calculated limit to manage risk.
3. **Multi-agent coordination:** Decide which agents to prioritize in a cartel based on their "Thermodynamic Reputation."
