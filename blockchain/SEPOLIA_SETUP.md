# 🚀 Sepolia Testnet Setup Guide

Follow these steps to deploy your AgroAgent Uganda contracts to Ethereum Sepolia testnet.

## 1. Get API Keys (Free)

### Alchemy API Key (Recommended)
1. Sign up at [alchemy.com](https://www.alchemy.com/)
2. Create a new app for "Ethereum Sepolia"
3. Copy your API key from the dashboard: 7e0fVk1Exovb2m50we8nO

### Alternative: Infura API Key
1. Sign up at [infura.io](https://infura.io/)
2. Create new project for Ethereum
3. Copy your Project ID

## 2. Create Test Wallet
```bash
# Generate a new wallet (use a test wallet only!)
# Never use your main wallet private key for development
```

**⚠️ SECURITY WARNING:** Only use a dedicated test wallet. Never use your main wallet!

## 3. Get Test ETH (Free)
Visit these faucets to get free Sepolia ETH:
- 🚿 [SepoliaFaucet.com](https://sepoliafaucet.com/)
- 🚿 [Chainlink Faucets](https://faucets.chain.link/sepolia)
- 🚿 [Alchemy Faucet](https://www.alchemy.com/faucets/ethereum-sepolia)

You need ~0.05 ETH for deployment.

## 4. Configure Environment
1. Copy `.env.example` to `.env`
2. Update with your values:
```bash
# Your Alchemy/Infura API
SEPOLIA_RPC_URL=https://eth-sepolia.g.alchemy.com/v2/7e0fVk1Exovb2m50we8nO

# Your test wallet private key (keep secret!)
PRIVATE_KEY=cf45fc5e764c8c8f3e280e27dd41e10cc7ec8e84ed11f6dfafccc6fb6eb2300f

# Optional: Etherscan API for contract verification
ETHERSCAN_API_KEY=AIT3MDM48Y2YBZ5S32B91UYZ5EF7CJGMUC
```

## 5. Deploy to Sepolia

### Install Dependencies
```bash
cd blockchain
npm install
```

### Compile Contracts
```bash
npm run compile
```

### Deploy to Sepolia
```bash
npm run deploy:sepolia
```

## 6. Verify Contracts (Optional)
```bash
# After deployment, verify on Etherscan
npx hardhat verify --network sepolia CONTRACT_ADDRESS
```

## 7. Update Backend Configuration
After deployment, update your backend `.env` file with the contract addresses:
```bash
IDENTITY_CONTRACT=0xYOUR_DEPLOYED_IDENTITY_ADDRESS
ESCROW_CONTRACT=0xYOUR_DEPLOYED_ESCROW_ADDRESS
```

## 🎉 You're Ready!
Your AgroAgent Uganda is now running on Ethereum Sepolia testnet!

## Useful Links
- 📊 [Sepolia Etherscan](https://sepolia.etherscan.io/)
- 🔌 [Add Sepolia to MetaMask](https://chainlist.org/chain/11155111)
- 📖 [Hardhat Documentation](https://hardhat.org/docs)

## Chain Details
- **Chain ID:** 11155111
- **Currency:** ETH (Test ETH)
- **RPC URL:** https://rpc.sepolia.org
- **Explorer:** https://sepolia.etherscan.io/