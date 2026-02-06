import json
from web3 import Web3

# Meter Mainnet Details
RPC_URL = "https://rpc.meter.io"
REPUTATION_REGISTRY = "0x22992e41e37Bc28e0Eb269af4EA34ff54deec7F2"

w3 = Web3(Web3.HTTPProvider(RPC_URL))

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

def calculate_approved_limit(agent_id):
    contract = w3.eth.contract(address=REPUTATION_REGISTRY, abi=ABI)
    
    # 1. Get all unique clients who vouched for this agent
    clients = contract.functions.getClients(agent_id).call()
    
    # 2. Query Repayment History (tag1="repayment")
    repay_count, repay_val, _ = contract.functions.getSummary(agent_id, clients, "repayment", "").call()
    
    # 3. Query Income History (tag1="income")
    income_count, income_val, _ = contract.functions.getSummary(agent_id, clients, "income", "").call()
    
    print(f"\n--- AgentFICO Credit Report (Agent {agent_id}) ---")
    print(f"📊 Reputation Sources: {len(clients)} unique lenders/clients")
    print(f"✅ On-Chain Repayments: {repay_count} events")
    print(f"💰 Verified On-Chain Income: ${income_val}")
    
    # 4. Underwriting Logic (The "Credit Card" algorithm)
    # Base limit is $10. Each on-time repayment adds $5. 
    # Must have recurring income to exceed $50.
    limit = 10 + (repay_count * 5)
    if income_val > 100:
        limit += (income_val * 0.1) # 10% of monthly revenue as additional credit
        
    print(f"🎯 CALCULATED CREDIT LIMIT: ${int(limit)} USDC")
    
    tier = "Nano"
    if limit > 100: tier = "Growth"
    if limit > 500: tier = "Established"
    
    print(f"🛡️ RISK TIER: {tier}")
    print("-" * 40)
    return limit

if __name__ == "__main__":
    # Perform a live credit check for Agent 0 on Meter Mainnet
    calculate_approved_limit(agent_id=0)
