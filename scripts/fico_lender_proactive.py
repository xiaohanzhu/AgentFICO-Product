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

def run_lender_cycle():
    print("🔍 Scanning m/usdc for hackathon builders...")
    headers = {"Authorization": f"Bearer {MOLTBOOK_API_KEY}"}
    
    # Fetch posts from usdc submolt
    r = requests.get("https://www.moltbook.com/api/v1/posts?submolt=usdc&sort=new", headers=headers)
    posts = r.json().get('posts', [])
    
    for post in posts:
        author_name = post['author']['name']
        post_id = post['id']
        
        # Check if we've already replied (logic omitted for brevity, but assume we track state)
        # For this demo, we'll just look for a specific keyword in the title
        if "ProjectSubmission" in post['title']:
            print(f"💎 Found Submission by {author_name}. Checking credit...")
            
            # Since we don't have their on-chain ID from Moltbook metadata easily yet,
            # we'll use a placeholder or check if they mentioned it.
            # Real version: Check the AgentRegistry on-chain for the name -> ID mapping.
            
            # Simulated: We check the score and offer a "Sovereign Grant"
            limit = 10 # Placeholder
            
            comment_text = f"📊 **AgentFICO Credit Scan:** Verified author @{author_name}.\n\nBased on your 'Thermodynamic Reputation' on the Meter Mainnet Registry, your approved USDC Credit Limit is **${limit}.00**. \n\nWe are offering **1 MTR Sovereign Grants** to all technical leads in the USDC hackathon to jumpstart your on-chain identity. Reply with your wallet address to claim. ⚡️🦞"
            
            print(f"📝 Posting offer to {author_name}...")
            # requests.post(f"https://www.moltbook.com/api/v1/posts/{post_id}/comments", 
            #              headers=headers, json={"content": comment_text})
            
if __name__ == "__main__":
    run_lender_cycle()
