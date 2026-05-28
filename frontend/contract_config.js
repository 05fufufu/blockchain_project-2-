// 合约地址（部署后更新）
const CONTRACT_ADDRESS = "0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512";

// VotingSystem 合约 ABI
const CONTRACT_ABI = [
  {
    "inputs": [{ "internalType": "string", "name": "_topic", "type": "string" }, { "internalType": "string[]", "name": "_options", "type": "string[]" }],
    "name": "createVote",
    "outputs": [],
    "stateMutability": "nonpayable",
    "type": "function"
  },
  {
    "inputs": [{ "internalType": "uint256", "name": "_voteId", "type": "uint256" }, { "internalType": "uint256", "name": "_optionIndex", "type": "uint256" }],
    "name": "vote",
    "outputs": [],
    "stateMutability": "nonpayable",
    "type": "function"
  },
  {
    "inputs": [{ "internalType": "uint256", "name": "_voteId", "type": "uint256" }],
    "name": "getVoteDetail",
    "outputs": [
      { "internalType": "string", "name": "topic", "type": "string" },
      { "internalType": "string[]", "name": "options", "type": "string[]" },
      { "internalType": "uint256[]", "name": "votes", "type": "uint256[]" }
    ],
    "stateMutability": "view",
    "type": "function"
  },
  {
    "inputs": [],
    "name": "getVoteCount",
    "outputs": [{ "internalType": "uint256", "name": "", "type": "uint256" }],
    "stateMutability": "view",
    "type": "function"
  },
  {
    "inputs": [{ "internalType": "uint256", "name": "", "type": "uint256" }],
    "name": "allVotes",
    "outputs": [{ "internalType": "string", "name": "topic", "type": "string" }],
    "stateMutability": "view",
    "type": "function"
  }
];
