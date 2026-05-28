# 区块链在线投票系统

基于以太坊智能合约的去中心化投票系统，采用 FastAPI + Solidity + ethers.js 三端架构。

## 项目架构

```
├── backend/                    # FastAPI 后端
│   ├── main.py                 # API 服务入口
│   └── requirements.txt        # Python 依赖
├── blockchain/                 # 智能合约
│   ├── contracts/
│   │   └── YourContract.sol    # VotingSystem 合约
│   ├── ignition/modules/
│   │   └── YourContract.js     # Hardhat Ignition 部署脚本
│   ├── scripts/
│   │   └── deploy.ts           # 部署脚本
│   ├── hardhat.config.js       # Hardhat 配置
│   └── package.json
└── frontend/                   # 前端页面
    ├── index.html              # 投票系统主页面
    ├── contract_read_test.html # 合约读取测试
    ├── wallet_test.html        # 钱包连接测试
    └── contract_config.js      # 合约地址与 ABI（统一引用）
```

## 技术栈

| 层 | 技术 |
|---|------|
| 前端 | HTML/CSS/JS, ethers.js v6 |
| 后端 | Python 3, FastAPI, PyMySQL |
| 区块链 | Solidity ^0.8.20, Hardhat v3, Ganache |
| 数据库 | MySQL 8 |

## 快速开始

### 环境要求

- Node.js >= 18
- Python >= 3.10
- MySQL 8
- MetaMask 浏览器插件
- Ganache (本地测试链)

### 1. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env`，填入你的数据库密码和 Ganache 私钥。

### 2. 启动 Ganache 本地链

在 Ganache 中创建新工作区，端口保持 `7545`（默认）。部署合约后记录生成的合约地址。

### 3. 部署智能合约

```bash
cd blockchain
npm install
npx hardhat compile
npx hardhat ignition deploy ignition/modules/YourContract.js --network ganache
```

部署成功后将合约地址更新到：
- `.env` 的 `CONTRACT_ADDRESS`
- `frontend/contract_config.js` 的 `CONTRACT_ADDRESS`

### 4. 初始化数据库

在 MySQL 中创建 `voting` 数据库并建表：

```sql
CREATE DATABASE IF NOT EXISTS voting DEFAULT CHARSET utf8mb4;
USE voting;

CREATE TABLE vote_topic (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE vote_option (
    id INT AUTO_INCREMENT PRIMARY KEY,
    topic_id INT NOT NULL,
    option_name VARCHAR(255) NOT NULL,
    vote_count INT DEFAULT 0,
    FOREIGN KEY (topic_id) REFERENCES vote_topic(id)
);
```

### 5. 启动后端

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

API 文档自动生成于 http://127.0.0.1:8000/docs

### 6. 启动前端

直接用浏览器打开 `frontend/index.html`，或通过简易 HTTP 服务器：

```bash
cd frontend
python -m http.server 3000
```

访问 http://localhost:3000，点击「连接钱包」授权 MetaMask。

## API 文档

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/topic/create` | 创建投票主题 |
| GET | `/api/topic/list` | 获取所有投票主题 |
| GET | `/api/option/list/{topic_id}` | 获取主题下的选项 |
| POST | `/api/vote` | 提交投票（DB 计数） |
| GET | `/api/blockchain/test` | 区块链连接测试 |
| GET | `/api/contract/info` | 获取合约地址与 ABI |

## 智能合约接口

```solidity
function createVote(string _topic, string[] _options) external;
function vote(uint _voteId, uint _optionIndex) external;
function getVoteCount() external view returns (uint);
function getVoteDetail(uint _voteId) external view returns (string, string[], uint[]);
```

## 使用流程

1. 在 MetaMask 中切换到 Ganache 网络 (Chain ID: 1337)
2. 使用 Ganache 提供的测试账户连接
3. 创建投票主题，填写至少2个候选项
4. 在首页选择投票活动参与投票
5. 查看实时投票结果

## 安全说明

- `.env` 文件已加入 `.gitignore`，不要将私钥提交到仓库
- 合约中的 `mapping(address => bool) hasVoted` 保证每人只能投一票
- 生产环境请使用 Infura/Alchemy 等节点服务替代 Ganache
