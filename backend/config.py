import os
from dotenv import load_dotenv

load_dotenv()

# App Settings
APP_NAME = "AgroAgent Uganda"
DEBUG = True

# Blockchain Settings
RPC_URL = os.getenv("RPC_URL", "https://eth-sepolia.g.alchemy.com/v2/YOUR_API_KEY")
ESCROW_CONTRACT = os.getenv("ESCROW_CONTRACT", "0x0000000000000000000000000000000000000000")
IDENTITY_CONTRACT = os.getenv("IDENTITY_CONTRACT", "0x0000000000000000000000000000000000000000")

# Agent API Keys (To be filled by user)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
SENTINEL_HUB_API_KEY = os.getenv("SENTINEL_HUB_API_KEY", "")
