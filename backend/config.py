import os
import json
from dotenv import load_dotenv

# Load .env from project root (override any local backend/.env)
_root_env = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env")
load_dotenv(_root_env, override=True)

# App Settings
APP_NAME = "AgroAgent Uganda"
DEBUG = True

# Ethereum Sepolia Testnet Settings
RPC_URL = os.getenv("SEPOLIA_RPC_URL", "https://rpc.sepolia.org")
ESCROW_CONTRACT = os.getenv("ESCROW_CONTRACT", "0x0000000000000000000000000000000000000000")
IDENTITY_CONTRACT = os.getenv("IDENTITY_CONTRACT", "0x0000000000000000000000000000000000000000")
MARKETPLACE_CONTRACT = os.getenv("MARKETPLACE_CONTRACT", "0x0000000000000000000000000000000000000000")
CARBON_CONTRACT = os.getenv("CARBON_CONTRACT", "0x0000000000000000000000000000000000000000")
CHAIN_ID = 11155111  # Sepolia Chain ID

# Backend wallet private key (for agent transactions)
AGENT_PRIVATE_KEY = os.getenv("AGENT_PRIVATE_KEY", "")

def load_contract_abi(contract_name):
    """Load ABI from blockchain artifacts directory"""
    base = os.path.dirname(os.path.abspath(__file__))
    # Try frontend/abis first (written by deploy script)
    abi_path = os.path.join(base, "..", "frontend", "abis", f"{contract_name}.json")
    if os.path.exists(abi_path):
        with open(abi_path) as f:
            data = json.load(f)
            return data.get("abi", data)
    # Try blockchain artifacts
    artifact_dirs = {
        "AgroIdentity": "AgroIdentityV2.sol",
        "AgroEscrow": "AgroEscrow.sol",
        "AgroMarketplace": "AgroMarketplace.sol",
        "AgriCarbonCredit": "AgriCarbonCredit.sol",
    }
    artifact_dir = artifact_dirs.get(contract_name, f"{contract_name}.sol")
    artifact_path = os.path.join(base, "..", "blockchain", "artifacts", "contracts", artifact_dir, f"{contract_name}.json")
    if os.path.exists(artifact_path):
        with open(artifact_path) as f:
            return json.load(f).get("abi", [])
    return []

def get_contract_addresses():
    """Get all deployed contract addresses"""
    return {
        "identity": IDENTITY_CONTRACT,
        "escrow": ESCROW_CONTRACT,
        "marketplace": MARKETPLACE_CONTRACT,
        "carbon": CARBON_CONTRACT,
    }

def contracts_deployed():
    """Check if contracts have been deployed (not zero addresses)"""
    zero = "0x0000000000000000000000000000000000000000"
    return IDENTITY_CONTRACT != zero and MARKETPLACE_CONTRACT != zero

# Agent API Keys (To be filled by user)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
SENTINEL_HUB_API_KEY = os.getenv("SENTINEL_HUB_API_KEY", "")

# Real-Time Data API Keys
# Market Data
ALPHA_VANTAGE_API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY", "")
CARBON_MARKET_API_KEY = os.getenv("CARBON_MARKET_API_KEY", "")

# Weather & Satellite Data  
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
NASA_API_KEY = os.getenv("NASA_API_KEY", "")

# Computer Vision
AZURE_COMPUTER_VISION_KEY = os.getenv("AZURE_COMPUTER_VISION_KEY", "")
AZURE_COMPUTER_VISION_ENDPOINT = os.getenv("AZURE_COMPUTER_VISION_ENDPOINT", "")

# Economic & SDG Data
WORLDBANK_API_KEY = os.getenv("WORLDBANK_API_KEY", "")
FAO_API_KEY = os.getenv("FAO_API_KEY", "")
FEWS_NET_API_KEY = os.getenv("FEWS_NET_API_KEY", "")

# Credit & Financial Data
UGANDA_CRB_API_KEY = os.getenv("UGANDA_CRB_API_KEY", "")

# Carbon Credits & Verification
VERRA_API_KEY = os.getenv("VERRA_API_KEY", "")
GOLD_STANDARD_API_KEY = os.getenv("GOLD_STANDARD_API_KEY", "")
