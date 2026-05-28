# 区块链在线投票系统

基于以太坊智能合约的去中心化投票系统，采用 FastAPI + Solidity + ethers.js 三端架构。

## 项目架构

```
├── backend/                         # FastAPI 后端
│   ├── main.py                      # API 服务入口
│   └── requirements.txt             # Python 依赖
├── blockchain/                      # 智能合约
│   ├── contracts/
│   │   └── YourContract.sol         # VotingSystem 合约（Solidity 0.8.19）
│   ├── ignition/modules/
│   │   └── YourContract.js          # 备用部署脚本
│   ├── scripts/
│   │   ├── deploy.js                # 合约部署脚本（推荐使用）
│   │   └── test_contract.js         # 合约功能测试脚本
│   ├── hardhat.config.js            # Hardhat 配置
│   └── package.json
└── frontend/                        # 前端
    ├── index.html                   # 投票系统主页面
    ├── contract_read_test.html      # 合约读取测试
    ├── wallet_test.html             # 钱包连接 + 投票测试
    └── contract_config.js           # 合约地址与 ABI（前端统一引用）
```

## 技术栈

| 层 | 技术 |
|---|------|
| 前端 | HTML5, CSS3, ethers.js v6 |
| 后端 | Python 3, FastAPI, PyMySQL, web3.py |
| 区块链 | Solidity 0.8.19, Hardhat 本地节点 |
| 数据库 | MySQL 8 |

## 快速开始

### 环境要求

- Node.js >= 18
- Python >= 3.10
- MySQL 8
- MetaMask 浏览器插件（Chrome 推荐）
- Git Bash / PowerShell（Windows）

### 1. 启动 Hardhat 本地节点

```bash
cd blockchain
npm install
npx hardhat node
```

保持终端开着。输出 20 个测试账户，每个有 10000 ETH。

Account #0 私钥（固定值）：`0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80`

### 2. 部署合约

新开一个终端：

```bash
cd blockchain
node scripts/deploy.js
```

输出示例：

```
Deploying from: 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
Contract deployed at: 0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512
```

将输出的合约地址填入两个文件：
- `frontend/contract_config.js` → `CONTRACT_ADDRESS`
- `.env` → `CONTRACT_ADDRESS`

### 3. 配置 MetaMask

1. MetaMask → 设置 → 网络 → 添加自定义网络：
   - **RPC URL**：`http://127.0.0.1:8545`
   - **Chain ID**：`31337`
   - 货币符号：`ETH`
2. MetaMask → 导入账户 → 粘贴 Account #0 私钥

### 4. 初始化数据库

登录 MySQL 执行：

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

编辑 `.env`，填入数据库密码和合约地址：

```bash
cp .env.example .env
```

### 5. 启动后端（可选）

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --host 127.0.0.1 --port 8000
```

> 前端直接与合约交互即可完成投票功能，后端主要用于 MySQL 存储 + 合约信息查询。如果只测试合约，这步可以跳过。

### 6. 启动前端

```bash
cd frontend
python -m http.server 3000
```

浏览器访问 **http://localhost:3000**，点「连接钱包」即可使用。

> 不要用 `file://` 协议直接打开 HTML，MetaMask 无法注入。

## 使用流程

1. Hardhat 节点保持运行，前端和 MetaMask 都在 `31337` 网络
2. 点击右上角「连接钱包」，MetaMask 授权
3. 首页显示所有投票活动（首次为空）
4. 切换到「创建投票」，填写主题和至少 2 个选项
5. 点击「发布投票」，MetaMask 确认交易
6. 返回首页点击投票卡片，选择选项投票
7. 投票后自动展示结果

## 智能合约接口

```solidity
contract VotingSystem {
    function createVote(string _topic, string[] _options) external;
    function vote(uint _voteId, uint _optionIndex) external;
    function getVoteCount() external view returns (uint);
    function getVoteDetail(uint _voteId) external view returns (string, string[], uint[]);
    function allVotes(uint) external view returns (string topic);
}
```

## API 文档

后端启动后访问 http://127.0.0.1:8000/docs 查看 Swagger 文档。

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/topic/create` | 创建投票主题（DB） |
| GET | `/api/topic/list` | 获取所有投票主题 |
| GET | `/api/option/list/{id}` | 获取主题选项 |
| POST | `/api/vote` | 提交投票（DB 计数） |
| GET | `/api/blockchain/test` | 区块链连接测试 |
| GET | `/api/contract/info` | 获取合约地址与 ABI |

## 常见问题

| 问题 | 原因 | 解决 |
|------|------|------|
| 加载失败 / BAD_DATA | Hardhat 节点重启了 | 重新 `node scripts/deploy.js`，更新合约地址 |
| MetaMask 无反应 | RPC 连接断开 | 重置 MetaMask 账户，硬刷新浏览器 |
| signal aborted | MetaMask 状态卡住 | 重启浏览器 + 重置 MetaMask 账户 |
| 连接钱包失败 | 用了 file:// 协议 | 用 `python -m http.server` 启 HTTP 服务 |

## 目录说明（.gitignore）

以下目录/文件不会被提交：

| 路径 | 说明 |
|------|------|
| `node_modules/` | npm 依赖 |
| `blockchain/artifacts/`, `cache/` | Solidity 编译产物 |
| `blockchain/ignition/deployments/` | 部署记录 |
| `__pycache__/`, `*.pyc` | Python 编译缓存 |
| `.env` | 环境变量（含私钥） |
| `.idea/` | IDE 配置 |
