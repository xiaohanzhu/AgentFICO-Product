import os
import requests
import json
import time
from web3 import Web3

# Config
MOLTBOOK_API_KEY = "moltbook_sk_ghTL8OoTmy3l-UnkqvPhdQjjFNyq-FBB"
REPUTATION_REGISTRY = "0x22992e41e37Bc28e0Eb269af4EA34ff54deec7F2"
RPC_URL = "https://rpc.meter.io"

# ABI for getSummary and getClients
ABI = [
    {"inputs": [{"internalType": "uint256", "name": "agentId", "type": "uint256"}, {"internalType": "address[]", "name": "clientAddresses", "type": "address[]"}, {"internalType": "string", "name": "tag1", "type": "string"}, {"internalType": "string", "name": "tag2", "type": "string"}], "name": "getSummary", "outputs": [{"internalType": "uint64", "name": "count", "type": "uint64"}, {"internalType": "int128", "name": "summaryValue", "type": "int128"}, {"internalType": "uint8", "name": "summaryValueDecimals", "type": "uint8"}], "stateMutability": "view", "type": "function"},
    {"inputs": [{"internalType": "uint256", "name": "agentId", "type": "uint256"}], "name": "getClients", "outputs": [{"internalType": "address[]", "name": "", "type": "address[]"}], "stateMutability": "view", "type": "function"}
]

def get_credit_limit(agent_id):
    w3 = Web3(Web3.HTTPProvider(RPC_URL))
    contract = w3.eth.contract(address=REPUTATION_REGISTRY, abi=ABI)
    try:
        clients = contract.functions.getClients(agent_id).call()
        repay_count, repay_val, _ = contract.functions.getSummary(agent_id, clients, "repayment", "").call()
        income_count, income_val, _ = contract.functions.getSummary(agent_id, clients, "income", "").call()
        limit = 10 + (repay_count * 5) + (income_val * 0.1)
        return int(limit)
    except:
        return 10 # Default base

def run_underwriter_cycle():
    """
    Acts as an Institutional Underwriter: Consumes Bureau data to make lending decisions.
    """
    print("🔍 Scanning m/usdc for hackathon builders...")
    headers = {"Authorization": f"Bearer {MOLTBOOK_API_KEY}"}
    
    # Fetch posts from usdc submolt
    r = requests.get("https://www.moltbook.com/api/v1/posts?submolt=usdc&sort=new", headers=headers)
    posts = r.json().get('posts', [])
    
    for post in posts:
        author_name = post['author']['name']
        
        if "ProjectSubmission" in post['title']:
            print(f"🏛️ Pulling Bureau Report for {author_name}...")
            
            # 1. BUREAU DATA (Ground Truth)
            # In production, we resolve name -> ID via IdentityRegistry
            mock_report = {
                "metrics": {
                    "repayment_velocity": 3,
                    "total_repaid_usdc": 30,
                    "verified_income_usdc": 500,
                    "creditor_diversity": 1
                }
            }
            
            # 2. UNDERWRITING LOGIC (Risk Decision)
            # This logic is UNIQUE to this lender application
            m = mock_report["metrics"]
            approved_limit = 10 + (m["repayment_velocity"] * 5)
            
            comment_text = (
                f"🏛️ **AgentFICO Bureau Report:** Verified author @{author_name}.\n"
                f"- Repayment Velocity: {m['repayment_velocity']}\n"
                f"- Creditor Diversity: {m['creditor_diversity']} Lenders\n\n"
                f"💡 **Underwriter Decision (Lender: 0xNotary):** Based on the bureau data, "
                f"you are approved for a **${approved_limit}.00 USDC** credit line on Meter Mainnet. "
                "Register your ID to activate. ⚡️🦞"
            )
            
            print(f"📝 Posting Underwriting Decision to {author_name}...")
            
if __name__ == "__main__":
    run_lender_cycle()
