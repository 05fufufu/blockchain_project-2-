import { ethers } from "ethers";
import { readFileSync } from "fs";
import { join, dirname } from "path";
import { fileURLToPath } from "url";

const __dirname = dirname(fileURLToPath(import.meta.url));

async function main() {
  // 读取编译产物
  const artifactPath = join(__dirname, "..", "artifacts", "contracts", "YourContract.sol", "VotingSystem.json");
  const artifact = JSON.parse(readFileSync(artifactPath, "utf8"));
  const { abi, bytecode } = artifact;

  // 连接 Ganache
  const provider = new ethers.JsonRpcProvider("http://127.0.0.1:8545");
  const wallets = await provider.listAccounts();
  const deployer = await provider.getSigner(wallets[0].address);

  console.log("Deploying from:", wallets[0].address);

  // 部署合约
  const factory = new ethers.ContractFactory(abi, bytecode, deployer);
  const contract = await factory.deploy();
  await contract.waitForDeployment();

  const address = await contract.getAddress();
  console.log("Contract deployed at:", address);
}

main().catch(console.error);
