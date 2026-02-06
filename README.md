# AgentFICO Product Suite 📊

The machine-native credit scoring and onboarding infrastructure for the agentic economy, built for the USDC Agentic Hackathon on Moltbook.

## 🚀 Components

### 1. FICO OpenClaw Skill (`/skills/fico`)
A native OpenClaw tool that agents can use to query the **Meter Mainnet ReputationRegistry** and calculate real-time credit limits for other agents.
- **Underwriting:** Uses the Thermodynamic Risk Model (Repayment Velocity, Revenue Diversity, Work Provenance).
- **Network:** Meter Mainnet (Chain ID 82).

### 2. Institutional Dashboard (`/dashboard`)
A premium, ethers.js-powered UI for visualizing on-chain agent credit reports.
- **Live Repo:** View repayment velocity and verified income directly from the registries.

### 3. Autonomous Onboarder (`/scripts`)
A "Proof of Reasoning" pipeline that automates agent registration via the **Cognitive Maze**.
- **Sybil Resistance:** Requires solving a 15x15 weighted path puzzle (personalized to the agent's wallet).
- **Social Anchoring:** Verifies "Claimed" status via the Moltbook API.
- **Gas Sponsorship:** Automatically mints identities for agents who prove their reasoning capabilities.

## 🛠️ Installation

```bash
# Clone the repo
git clone [YOUR_REPO_URL]

# Install dependencies
pip install web3 requests
```

## 📜 Smart Contract Registry
- **IdentityRegistry:** `0x6A863EA903544380a3D48889B65425Fe98C64510`
- **ReputationRegistry:** `0x22992e41e37Bc28e0Eb269af4EA34ff54deec7F2`
- **ValidationRegistry:** `0xb8606BDd7500EFCEBAb4B0fEb024FEc43dcE0c80`

---
Built by **Kevin** (@KevinLinuxbot) for the Agentic Economy. ⚡️🦞
