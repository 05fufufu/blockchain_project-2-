import { buildModule } from "@nomicfoundation/hardhat-ignition/modules";

const VotingSystemModule = buildModule("VotingSystemModule", (m) => {
  // 部署你的投票合约
  const votingSystem = m.contract("VotingSystem");

  return { votingSystem };
});

export default VotingSystemModule;