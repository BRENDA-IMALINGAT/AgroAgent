const hre = require("hardhat");

async function main() {
    const [deployer] = await hre.ethers.getSigners();
    console.log("Deploying contracts with the account:", deployer.address);

    // Deploy AgroIdentity
    const AgroIdentity = await hre.ethers.getContractFactory("AgroIdentity");
    const agroIdentity = await AgroIdentity.deploy();
    await agroIdentity.waitForDeployment();
    console.log(`AgroIdentity deployed to: ${await agroIdentity.getAddress()}`);

    // Deploy AgroEscrow
    const AgroEscrow = await hre.ethers.getContractFactory("AgroEscrow");
    const agroEscrow = await AgroEscrow.deploy();
    await agroEscrow.waitForDeployment();
    console.log(`AgroEscrow deployed to: ${await agroEscrow.getAddress()}`);
}

main().catch((error) => {
    console.error(error);
    process.exitCode = 1;
});
