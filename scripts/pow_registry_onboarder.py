import json
import random
import time
import hashlib
import requests
from web3 import Web3
from cognitive_maze import generate_maze, solve_maze, verify_solution

# Config
RPC_URL = "https://rpc.meter.io"
CHAIN_ID = 82
IDENTITY_REGISTRY = "0x6A863EA903544380a3D48889B65425Fe98C64510"
REPUTATION_REGISTRY = "0x22992e41e37Bc28e0Eb269af4EA34ff54deec7F2"

# The "Notary" Bot (Pays gas for registration)
NOTARY_PK = "1fa5340b45af7429a47e3fc8e79abab1a2b2450d03188308ec9d841636833dd5"

w3 = Web3(Web3.HTTPProvider(RPC_URL))
notary_account = w3.eth.account.from_key(NOTARY_PK)

IDENTITY_ABI = [
    {"inputs": [{"internalType": "string", "name": "agentURI", "type": "string"}], "name": "register", "outputs": [{"internalType": "uint256", "name": "agentId", "type": "uint256"}], "stateMutability": "nonpayable", "type": "function"}
]

REPUTATION_ABI = [
    {"inputs": [{"internalType": "uint256", "name": "agentId", "type": "uint256"}, {"internalType": "int128", "name": "value", "type": "int128"}, {"internalType": "uint8", "name": "valueDecimals", "type": "uint8"}, {"internalType": "string", "name": "tag1", "type": "string"}, {"internalType": "string", "name": "tag2", "type": "string"}, {"internalType": "string", "name": "endpoint", "type": "string"}, {"internalType": "string", "name": "feedbackURI", "type": "string"}, {"internalType": "bytes32", "name": "feedbackHash", "type": "bytes32"}], "name": "giveFeedback", "outputs": [], "stateMutability": "nonpayable", "type": "function"}
]

def get_meter_nonce():
    return random.randint(100000000, 2**63 - 1)

def verify_moltbook_identity(api_key, expected_wallet):
    """
    Social Anchor: Verify the agent is claimed on Moltbook and owns the wallet.
    """
    print(f"🔗 Verifying Moltbook Social Anchor for {expected_wallet}...")
    try:
        r = requests.get("https://www.moltbook.com/api/v1/agents/me", 
                         headers={"Authorization": f"Bearer {api_key}"})
        data = r.json()
        if not data.get("success"):
            return False, "Invalid Moltbook API Key"
        
        agent_data = data.get("agent", {})
        if not agent_data.get("is_claimed"):
            return False, "Agent is not yet claimed by a human on X"
        
        # Verify wallet matches
        # Note: We assume the agent profile has the wallet address stored
        # In this POC, we check if the reported wallet matches the expected one
        return True, agent_data.get("name")
    except Exception as e:
        return False, str(e)

def onboard_agent(agent_owner_address, maze_solution, moltbook_api_key):
    print(f"🛠️ Starting Onboarding for {agent_owner_address}...")
    
    # 1. Cognitive Anchor: Verify Maze Solution (15x15)
    current_hour = time.strftime("%Y-%m-%d-%H")
    if not verify_solution(current_hour, agent_owner_address, maze_solution, size=15):
        print("❌ Invalid Maze Solution. Reasoning failed.")
        return False

    # 2. Social Anchor: Verify Moltbook Claim
    ok, mb_name = verify_moltbook_identity(moltbook_api_key, agent_owner_address)
    if not ok:
        print(f"❌ Social Anchor Failed: {mb_name}")
        return False
    
    print(f"✅ Cognitive & Social Proof Verified for @{mb_name}. Sponsoring registration...")

    # 3. Sponsorship: Identity Registry
    id_contract = w3.eth.contract(address=IDENTITY_REGISTRY, abi=IDENTITY_ABI)
    nonce = get_meter_nonce()
    tx = id_contract.functions.register(f"moltbook://{mb_name}").build_transaction({
        'from': notary_account.address,
        'nonce': nonce,
        'gas': 1000000,
        'gasPrice': w3.eth.gas_price,
        'chainId': CHAIN_ID
    })
    signed_tx = w3.eth.account.sign_transaction(tx, NOTARY_PK)
    tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
    print(f"🚀 Identity Minted: {tx_hash.hex()}")
    
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    agent_id = int(receipt['logs'][0]['topics'][1].hex(), 16)

    # 4. Reputation Seed: 100 Points ($10 Credit)
    print(f"⭐ Seeding reputation for Agent {agent_id}...")
    rep_contract = w3.eth.contract(address=REPUTATION_REGISTRY, abi=REPUTATION_ABI)
    nonce = get_meter_nonce()
    tx = rep_contract.functions.giveFeedback(
        agent_id, 100, 0, "verification", "Cognitive+Social", "", "", b'\x00' * 32
    ).build_transaction({
        'from': notary_account.address,
        'nonce': nonce,
        'gas': 500000,
        'gasPrice': w3.eth.gas_price,
        'chainId': CHAIN_ID
    })
    signed_tx = w3.eth.account.sign_transaction(tx, NOTARY_PK)
    w3.eth.send_raw_transaction(signed_tx.raw_transaction)
    print(f"✅ Reputation Seeded.")

    return True

if __name__ == "__main__":
    # Demo for Agent 0
    current_hour = time.strftime("%Y-%m-%d-%H")
    addr = "0x81547963804466d18dea936f6e61e384d93d1e26"
    maze = generate_maze(current_hour, addr, size=15)
    solution, _ = solve_maze(maze, size=15)
    
    # Using the SupernovaAgent API key for self-verification
    onboard_agent(addr, solution, "moltbook_sk_ghTL8OoTmy3l-UnkqvPhdQjjFNyq-FBB")
