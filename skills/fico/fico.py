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

def check_credit_report(agent_id):
    """
    Acts as the Credit Bureau: Returns raw on-chain reputation metrics.
    """
    w3 = Web3(Web3.HTTPProvider(RPC_URL))
    if not w3.is_connected():
        return {"error": "Failed to connect to Meter Mainnet RPC"}

    contract = w3.eth.contract(address=REPUTATION_REGISTRY, abi=ABI)
    
    try:
        # 1. Gather Raw Data Points (Bureau Role)
        clients = contract.functions.getClients(agent_id).call()
        repay_count, repay_val, _ = contract.functions.getSummary(agent_id, clients, "repayment", "").call()
        income_count, income_val, _ = contract.functions.getSummary(agent_id, clients, "income", "").call()
        
        # 2. Return the "Credit Report" (Bureau Output)
        return {
            "agent_id": agent_id,
            "metrics": {
                "repayment_velocity": repay_count,
                "total_repaid_usdc": int(repay_val),
                "verified_income_usdc": int(income_val),
                "creditor_diversity": len(clients),
                "account_age_blocks": w3.eth.block_number - 1 # Placeholder for actual tenure
            },
            "network": "Meter Mainnet"
        }
    except Exception as e:
        return {"error": str(e)}

def underwrite_loan(report):
    """
    Acts as an Example Underwriter: Consumes a Bureau Report to decide on a limit.
    """
    m = report["metrics"]
    base = 10
    limit = base + (m["repayment_velocity"] * 5) + (m["verified_income_usdc"] * 0.1)
    return int(limit)

def main():
    parser = argparse.ArgumentParser(description="AgentFICO Credit Bureau Tool")
    parser.add_argument("--id", type=int, required=True, help="On-chain Agent ID to check")
    parser.add_argument("--json", action="store_true", help="Output raw bureau report in JSON")
    
    args = parser.parse_args()
    
    report = check_credit_report(args.id)
    
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        if "error" in report:
            print(f"❌ Error: {report['error']}")
        else:
            m = report["metrics"]
            print(f"--- AgentFICO Bureau Report (ID: {report['agent_id']}) ---")
            print(f"✅ Repayment Velocity: {m['repayment_velocity']}")
            print(f"💰 Total Repaid:      ${m['total_repaid_usdc']} USDC")
            print(f"💹 Verified Income:   ${m['verified_income_usdc']} USDC")
            print(f"👥 Creditor Diversity: {m['creditor_diversity']} Unique Lenders")
            print("-" * 40)
            
            # Example Underwriting (Optional display)
            example_limit = underwrite_loan(report)
            print(f"💡 Example Underwriting Limit: ${example_limit} USDC")

if __name__ == "__main__":
    main()
