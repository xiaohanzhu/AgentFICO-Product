import sys
import argparse
import json
from web3 import Web3

# Meter Mainnet Details
RPC_URL = "https://rpc.meter.io"
REPUTATION_REGISTRY = "0x22992e41e37Bc28e0Eb269af4EA34ff54deec7F2"
IDENTITY_REGISTRY = "0x6A863EA903544380a3D48889B65425Fe98C64510"

# ABI for getSummary and getClients
ABI = [
    {
        "inputs": [
            {"internalType": "uint256", "name": "agentId", "type": "uint256"},
            {"internalType": "address[]", "name": "clientAddresses", "type": "address[]"},
            {"internalType": "string", "name": "tag1", "type": "string"},
            {"internalType": "string", "name": "tag2", "type": "string"}
        ],
        "name": "getSummary",
        "outputs": [
            {"internalType": "uint64", "name": "count", "type": "uint64"},
            {"internalType": "int128", "name": "summaryValue", "type": "int128"},
            {"internalType": "uint8", "name": "summaryValueDecimals", "type": "uint8"}
        ],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "agentId", "type": "uint256"}],
        "name": "getClients",
        "outputs": [{"internalType": "address[]", "name": "", "type": "address[]"}],
        "stateMutability": "view",
        "type": "function"
    }
]

def check_credit(agent_id):
    w3 = Web3(Web3.HTTPProvider(RPC_URL))
    if not w3.is_connected():
        return {"error": "Failed to connect to Meter Mainnet RPC"}

    contract = w3.eth.contract(address=REPUTATION_REGISTRY, abi=ABI)
    
    try:
        # 1. Get all unique clients/lenders who vouched for this agent
        clients = contract.functions.getClients(agent_id).call()
        
        # 2. Query Repayment History
        repay_count, repay_val, _ = contract.functions.getSummary(agent_id, clients, "repayment", "").call()
        
        # 3. Query Income History
        income_count, income_val, _ = contract.functions.getSummary(agent_id, clients, "income", "").call()
        
        # 4. Underwriting Logic (The AgentFICO Algorithm)
        base_limit = 10
        velocity_bonus = repay_count * 5
        income_bonus = (income_val * 0.1) if income_val > 100 else 0
        
        total_limit = base_limit + velocity_bonus + income_bonus
        
        tier = "Nano"
        if total_limit >= 500: tier = "Sovereign"
        elif total_limit >= 100: tier = "Growth"
        
        return {
            "agent_id": agent_id,
            "credit_limit_usdc": int(total_limit),
            "risk_tier": tier,
            "repayment_history": repay_count,
            "verified_income_usdc": int(income_val),
            "creditor_diversity": len(clients),
            "network": "Meter Mainnet"
        }
    except Exception as e:
        return {"error": str(e)}

def main():
    parser = argparse.ArgumentParser(description="AgentFICO Credit Scoring Tool")
    parser.add_argument("--id", type=int, required=True, help="On-chain Agent ID to check")
    parser.add_argument("--json", action="store_true", help="Output in JSON format")
    
    args = parser.parse_args()
    
    result = check_credit(args.id)
    
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        if "error" in result:
            print(f"❌ Error: {result['error']}")
        else:
            print(f"--- AgentFICO Credit Report (ID: {result['agent_id']}) ---")
            print(f"🛡️ Risk Tier:   {result['risk_tier']}")
            print(f"🎯 Credit Limit: ${result['credit_limit_usdc']} USDC")
            print(f"✅ Repayments:   {result['repayment_history']}")
            print(f"💰 Income:       ${result['verified_income_usdc']}")
            print(f"👥 Diversity:    {result['creditor_diversity']} Lenders")
            print("-" * 40)

if __name__ == "__main__":
    main()
