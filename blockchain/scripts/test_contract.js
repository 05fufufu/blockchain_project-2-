import { ethers } from "ethers";
import { readFileSync } from "fs";
import { join, dirname } from "path";
import { fileURLToPath } from "url";

const __dirname = dirname(fileURLToPath(import.meta.url));

const artifact = JSON.parse(
  readFileSync(join(__dirname, "..", "artifacts", "contracts", "YourContract.sol", "VotingSystem.json"), "utf8")
);

const provider = new ethers.JsonRpcProvider("http://127.0.0.1:8545");
const wallet = new ethers.Wallet("0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80", provider); // Hardhat Account #0

async function main() {
  const contract = new ethers.Contract("0x5FbDB2315678afecb367f032d93F642f64180aa3", artifact.abi, wallet);

  console.log("1. getVoteCount:", Number(await contract.getVoteCount()));

  console.log("2. 创建投票中...");
  const tx = await contract.createVote("测试投票", ["选项A", "选项B"]);
  console.log("   txHash:", tx.hash);
  await tx.wait();
  console.log("   已确认!");

  console.log("3. getVoteCount:", Number(await contract.getVoteCount()));

  const detail = await contract.getVoteDetail(0);
  console.log("4. 投票详情:", detail.topic, detail.options, detail.votes.map(v => Number(v)));
}

main().catch(err => console.error("失败:", err.reason || err.message));
