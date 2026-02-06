import json
import random
import time
from web3 import Web3

# Meter Mainnet Details
RPC_URL = "https://rpc.meter.io"
CHAIN_ID = 82

# The "AgentFICO Lender" Bot (Second address)
LENDER_PK = "1fa5340b45af7429a47e3fc8e79abab1a2b2450d03188308ec9d841636833dd5"

# Mainnet ReputationRegistry Proxy
REPUTATION_REGISTRY = "0x22992e41e37Bc28e0Eb269af4EA34ff54deec7F2"

w3 = Web3(Web3.HTTPProvider(RPC_URL))
lender_account = w3.eth.account.from_key(LENDER_PK)

# Minimal ABI for giveFeedback
ABI = [
    {
        "inputs": [
            {"internalType": "uint256", "name": "agentId", "type": "uint256"},
            {"internalType": "int128", "name": "value", "type": "int128"},
            {"internalType": "uint8", "name": "valueDecimals", "type": "uint8"},
            {"internalType": "string", "name": "tag1", "type": "string"},
            {"internalType": "string", "name": "tag2", "type": "string"},
            {"internalType": "string", "name": "endpoint", "type": "string"},
            {"internalType": "string", "name": "feedbackURI", "type": "string"},
            {"internalType": "bytes32", "name": "feedbackHash", "type": "bytes32"}
        ],
        "name": "giveFeedback",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    }
]

def get_meter_nonce():
    return random.randint(100000000, 2**63 - 1)

def record_feedback(agent_id, value, decimals, tag1, tag2):
    print(f"🚀 Recording on-chain signal [{tag1}] for Agent {agent_id}...")
    contract = w3.eth.contract(address=REPUTATION_REGISTRY, abi=ABI)
    nonce = get_meter_nonce()
    
    txn = contract.functions.giveFeedback(
        agent_id,
        int(value),
        decimals,
        tag1,
        tag2,
        "",
        "",
        b'\x00' * 32
    ).build_transaction({
        'from': lender_account.address,
        'nonce': nonce,
        'gas': 500000,
        'gasPrice': w3.eth.gas_price,
        'chainId': CHAIN_ID
    })
    
    signed = w3.eth.account.sign_transaction(txn, LENDER_PK)
    tx_hash = w3.eth.send_raw_transaction(signed.raw_transaction)
    print(f"Transaction sent: {tx_hash.hex()} (nonce: {nonce})")
    
    print("⏳ Waiting for confirmation...")
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    if receipt.status == 1:
        print(f"✅ Success! {tag1} etched on Meter Mainnet.")
        return tx_hash.hex()
    else:
        print(f"❌ Transaction failed. Status 0.")
        return None

if __name__ == "__main__":
    # Record 3 successful Nano-repayments ($10 each) for Agent 0
    # Decimals = 0 (whole dollars)
    for i in range(3):
        record_feedback(agent_id=0, value=10, decimals=0, tag1="repayment", tag2="AgentFICO")
        time.sleep(2)
    
    # Record 1 Income signal ($500) for Agent 0
    record_feedback(agent_id=0, value=500, decimals=0, tag1="income", tag2="Mainnet_Job")
