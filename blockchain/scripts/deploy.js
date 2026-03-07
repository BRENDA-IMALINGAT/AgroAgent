const hre = require("hardhat");
const fs = require("fs");
const path = require("path");

async function main() {
    const [deployer] = await hre.ethers.getSigners();
    
    console.log("\n🚀 Deploying AgroAgent Uganda contracts...");
    console.log("📍 Network:", hre.network.name);
    console.log("👤 Deployer account:", deployer.address);
    
    // Check deployer balance
    const balance = await hre.ethers.provider.getBalance(deployer.address);
    console.log("💰 Account balance:", hre.ethers.formatEther(balance), "ETH");
    
    if (balance < hre.ethers.parseEther("0.01")) {
        console.log("⚠️  WARNING: Low balance! You need test ETH from:");
        console.log("   🔗 https://sepoliafaucet.com/");
        console.log("   🔗 https://faucets.chain.link/sepolia");
        console.log("   🔗 https://www.alchemy.com/faucets/ethereum-sepolia\n");
    }

    // ============ 1. Deploy AgroIdentity (V2) ============
    console.log("\n📄 [1/4] Deploying AgroIdentity contract...");
    const AgroIdentity = await hre.ethers.getContractFactory("contracts/AgroIdentityV2.sol:AgroIdentity");
    const agroIdentity = await AgroIdentity.deploy();
    await agroIdentity.waitForDeployment();
    const identityAddress = await agroIdentity.getAddress();
    console.log("✅ AgroIdentity deployed to:", identityAddress);

    // ============ 2. Deploy AgroEscrow ============
    console.log("\n📄 [2/4] Deploying AgroEscrow contract...");
    const AgroEscrow = await hre.ethers.getContractFactory("AgroEscrow");
    const agroEscrow = await AgroEscrow.deploy();
    await agroEscrow.waitForDeployment();
    const escrowAddress = await agroEscrow.getAddress();
    console.log("✅ AgroEscrow deployed to:", escrowAddress);

    // ============ 3. Deploy AgroMarketplace ============
    console.log("\n📄 [3/4] Deploying AgroMarketplace contract...");
    const AgroMarketplace = await hre.ethers.getContractFactory("AgroMarketplace");
    const agroMarketplace = await AgroMarketplace.deploy(identityAddress);
    await agroMarketplace.waitForDeployment();
    const marketplaceAddress = await agroMarketplace.getAddress();
    console.log("✅ AgroMarketplace deployed to:", marketplaceAddress);

    // ============ 4. Deploy AgriCarbonCredit ============
    console.log("\n📄 [4/4] Deploying AgriCarbonCredit contract...");
    const AgriCarbonCredit = await hre.ethers.getContractFactory("AgriCarbonCredit");
    const agriCarbonCredit = await AgriCarbonCredit.deploy(identityAddress);
    await agriCarbonCredit.waitForDeployment();
    const carbonAddress = await agriCarbonCredit.getAddress();
    console.log("✅ AgriCarbonCredit deployed to:", carbonAddress);

    // ============ 5. Grant Agent Roles ============
    console.log("\n🔐 Granting agent roles to deployer...");

    // Grant TRUST_AGENT_ROLE on AgroIdentity
    const TRUST_AGENT_ROLE = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("TRUST_AGENT_ROLE"));
    const SENTINEL_AGENT_ROLE = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("SENTINEL_AGENT_ROLE"));
    const BROKER_AGENT_ROLE = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("BROKER_AGENT_ROLE"));
    const IMPACT_AGENT_ROLE = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("IMPACT_AGENT_ROLE"));
    const VERIFIER_ROLE = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("VERIFIER_ROLE"));

    // Marketplace roles (deployer acts as backend agent)
    await agroMarketplace.grantRole(TRUST_AGENT_ROLE, deployer.address);
    await agroMarketplace.grantRole(SENTINEL_AGENT_ROLE, deployer.address);
    await agroMarketplace.grantRole(BROKER_AGENT_ROLE, deployer.address);
    console.log("   ✅ Marketplace: TRUST, SENTINEL, BROKER roles granted");

    // CarbonCredit roles
    await agriCarbonCredit.grantRole(IMPACT_AGENT_ROLE, deployer.address);
    await agriCarbonCredit.grantRole(VERIFIER_ROLE, deployer.address);
    console.log("   ✅ CarbonCredit: IMPACT_AGENT, VERIFIER roles granted");

    // Identity roles (already granted in constructor, but grant TRUST_AGENT for marketplace contract)
    await agroIdentity.grantRole(TRUST_AGENT_ROLE, marketplaceAddress);
    console.log("   ✅ Identity: TRUST_AGENT role granted to Marketplace contract");

    // ============ 6. Write deployment addresses ============
    const addresses = {
        network: hre.network.name,
        chainId: hre.network.config.chainId || 1337,
        deployer: deployer.address,
        deployedAt: new Date().toISOString(),
        contracts: {
            AgroIdentity: identityAddress,
            AgroEscrow: escrowAddress,
            AgroMarketplace: marketplaceAddress,
            AgriCarbonCredit: carbonAddress
        }
    };

    // Save deployment addresses JSON
    const deploymentsDir = path.join(__dirname, "..", "deployments");
    if (!fs.existsSync(deploymentsDir)) fs.mkdirSync(deploymentsDir);
    const deployFile = path.join(deploymentsDir, `${hre.network.name}.json`);
    fs.writeFileSync(deployFile, JSON.stringify(addresses, null, 2));
    console.log(`\n📝 Deployment addresses saved to: ${deployFile}`);

    // Write/update .env in project root
    const envPath = path.join(__dirname, "..", "..", ".env");
    const envLines = [
        `# AgroAgent Contract Addresses (${hre.network.name}) - deployed ${new Date().toISOString()}`,
        `IDENTITY_CONTRACT=${identityAddress}`,
        `ESCROW_CONTRACT=${escrowAddress}`,
        `MARKETPLACE_CONTRACT=${marketplaceAddress}`,
        `CARBON_CONTRACT=${carbonAddress}`,
    ];
    
    // Read existing .env and update/append contract addresses
    let existingEnv = "";
    if (fs.existsSync(envPath)) {
        existingEnv = fs.readFileSync(envPath, "utf-8");
        // Remove old contract address lines
        existingEnv = existingEnv
            .split("\n")
            .filter(line => !line.match(/^(IDENTITY_CONTRACT|ESCROW_CONTRACT|MARKETPLACE_CONTRACT|CARBON_CONTRACT|# AgroAgent Contract)/))
            .join("\n")
            .trim();
        existingEnv += "\n\n";
    }
    fs.writeFileSync(envPath, existingEnv + envLines.join("\n") + "\n");
    console.log(`📝 Contract addresses written to .env`);

    // Save ABIs for frontend
    const abisDir = path.join(__dirname, "..", "..", "frontend", "abis");
    if (!fs.existsSync(abisDir)) fs.mkdirSync(abisDir, { recursive: true });

    const contractNames = ["AgroIdentityV2", "AgroEscrow", "AgroMarketplace", "AgriCarbonCredit"];
    const abiSourceDirs = {
        "AgroIdentityV2": "AgroIdentityV2.sol",
        "AgroEscrow": "AgroEscrow.sol",
        "AgroMarketplace": "AgroMarketplace.sol",
        "AgriCarbonCredit": "AgriCarbonCredit.sol"
    };

    for (const name of contractNames) {
        const artifactDir = abiSourceDirs[name];
        // The compiled contract name inside V2 is still "AgroIdentity"
        const jsonName = name === "AgroIdentityV2" ? "AgroIdentity" : name;
        const artifactPath = path.join(__dirname, "..", "artifacts", "contracts", artifactDir, `${jsonName}.json`);
        if (fs.existsSync(artifactPath)) {
            const artifact = JSON.parse(fs.readFileSync(artifactPath, "utf-8"));
            const abiFile = path.join(abisDir, `${jsonName}.json`);
            fs.writeFileSync(abiFile, JSON.stringify({ abi: artifact.abi, address: addresses.contracts[name === "AgroIdentityV2" ? "AgroIdentity" : name] }, null, 2));
            console.log(`   📄 ABI saved: frontend/abis/${jsonName}.json`);
        }
    }

    // Also write a combined config for the frontend
    const frontendConfig = {
        network: hre.network.name,
        chainId: addresses.chainId,
        rpcUrl: hre.network.config.url || "http://127.0.0.1:8545",
        contracts: addresses.contracts
    };
    fs.writeFileSync(path.join(abisDir, "config.json"), JSON.stringify(frontendConfig, null, 2));
    console.log(`   📄 Frontend config saved: frontend/abis/config.json`);

    // ============ Display Summary ============
    console.log("\n🎉 DEPLOYMENT COMPLETE!");
    console.log("═══════════════════════════════════════════════════════════");
    console.log(`📋 AgroIdentity:     ${identityAddress}`);
    console.log(`📋 AgroEscrow:       ${escrowAddress}`);
    console.log(`📋 AgroMarketplace:  ${marketplaceAddress}`);
    console.log(`📋 AgriCarbonCredit: ${carbonAddress}`);
    
    if (hre.network.name === "sepolia") {
        console.log(`\n🔍 Verify on Etherscan:`);
        console.log(`   Identity:    https://sepolia.etherscan.io/address/${identityAddress}`);
        console.log(`   Escrow:      https://sepolia.etherscan.io/address/${escrowAddress}`);
        console.log(`   Marketplace: https://sepolia.etherscan.io/address/${marketplaceAddress}`);
        console.log(`   Carbon:      https://sepolia.etherscan.io/address/${carbonAddress}`);
    }
    
    console.log("\n🚀 Ready to launch AgroAgent Uganda on blockchain!");
}

main().catch((error) => {
    console.error("❌ Deployment failed:", error);
    process.exitCode = 1;
});
