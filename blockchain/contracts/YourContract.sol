// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract VotingSystem {
    // 投票结构体：存储主题、候选项、得票数
    struct Vote {
        string topic;       // 投票主题
        string[] options;   // 候选项列表
        uint[] votes;       // 对应候选项的票数
        mapping(address => bool) hasVoted; // 记录谁投过票
    }

    // 所有投票列表
    Vote[] public allVotes;

    // 1. 创建投票：传入主题和候选项（已修复）
    function createVote(string calldata _topic, string[] calldata _options) external {
        require(_options.length >= 2, unicode"至少需要2个候选项");
        
        Vote storage newVote = allVotes.push();
        newVote.topic = _topic;
        
        // 循环拷贝 calldata 数组到 storage 数组
        for (uint256 i = 0; i < _options.length; i++) {
            newVote.options.push(_options[i]);
        }
        
        newVote.votes = new uint[](_options.length);
    }

    // 2. 投票：传入投票ID和选项索引
    function vote(uint _voteId, uint _optionIndex) external {
        require(_voteId < allVotes.length, unicode"投票不存在");
        Vote storage voteInfo = allVotes[_voteId];
        require(!voteInfo.hasVoted[msg.sender], unicode"你已经投过票了");
        require(_optionIndex < voteInfo.options.length, unicode"选项不存在");
        
        voteInfo.hasVoted[msg.sender] = true;
        voteInfo.votes[_optionIndex]++;
    }

    // 3. 查询投票详情（添加校验）
    function getVoteDetail(uint _voteId) external view returns (
        string memory topic,
        string[] memory options,
        uint[] memory votes
    ) {
        require(_voteId < allVotes.length, unicode"投票不存在"); // 新增合法性校验
        Vote storage voteInfo = allVotes[_voteId];
        return (voteInfo.topic, voteInfo.options, voteInfo.votes);
   }

    // 4. 获取总投票数量
    function getVoteCount() external view returns (uint) {
        return allVotes.length;
    }
}