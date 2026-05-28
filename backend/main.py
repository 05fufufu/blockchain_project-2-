import json
import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pymysql
from web3 import Web3

load_dotenv()

# --- 配置（从 .env 加载）---
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "voting")

RPC_URL = os.getenv("RPC_URL", "http://127.0.0.1:7545")
CONTRACT_ADDRESS = os.getenv("CONTRACT_ADDRESS", "")
CHAIN_ID = int(os.getenv("CHAIN_ID", "1337"))
PRIVATE_KEY = os.getenv("PRIVATE_KEY", "")

w3 = Web3(Web3.HTTPProvider(RPC_URL))

# 加载合约 ABI
_abi_path = os.path.join(os.path.dirname(__file__), os.pardir, "blockchain", "artifacts",
                         "contracts", "YourContract.sol", "VotingSystem.json")

def _load_contract_abi():
    if not CONTRACT_ADDRESS:
        return None
    if os.path.exists(_abi_path):
        with open(_abi_path, "r", encoding="utf-8") as f:
            compiled = json.load(f)
            return compiled["abi"]
    return None

CONTRACT_ABI = _load_contract_abi()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db_connection():
    try:
        conn = pymysql.connect(
            host=DB_HOST, port=DB_PORT, user=DB_USER,
            password=DB_PASSWORD, database=DB_NAME,
            charset="utf8mb4", cursorclass=pymysql.cursors.DictCursor,
        )
        return conn
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"数据库连接失败：{str(e)}")


# --- 请求模型 ---
class VotingTopicCreate(BaseModel):
    title: str
    description: str
    option_names: list[str]


class VoteRequest(BaseModel):
    topic_id: int
    option_id: int
    wallet_address: str


# --- API ---
@app.post("/api/topic/create")
def create_topic(data: VotingTopicCreate):
    if len(data.option_names) < 2:
        raise HTTPException(status_code=400, detail="至少需要2个投票选项")
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO vote_topic (title, description) VALUES (%s, %s)",
            (data.title, data.description),
        )
        topic_id = cursor.lastrowid
        for name in data.option_names:
            cursor.execute(
                "INSERT INTO vote_option (topic_id, option_name) VALUES (%s, %s)",
                (topic_id, name),
            )
        conn.commit()
        return {"success": True, "topic_id": topic_id, "message": "投票主题创建成功"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"创建失败：{str(e)}")
    finally:
        cursor.close()
        conn.close()


@app.get("/api/topic/list")
def get_all_topics():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM vote_topic ORDER BY create_time DESC")
        return cursor.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败：{str(e)}")
    finally:
        cursor.close()
        conn.close()


@app.get("/api/option/list/{topic_id}")
def get_topic_options(topic_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT * FROM vote_option WHERE topic_id = %s", (topic_id,)
        )
        return cursor.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败：{str(e)}")
    finally:
        cursor.close()
        conn.close()


@app.post("/api/vote")
def vote(req: VoteRequest):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE vote_option SET vote_count = vote_count + 1 WHERE id = %s AND topic_id = %s",
            (req.option_id, req.topic_id),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=400, detail="投票选项不存在")
        conn.commit()
        return {"success": True, "message": "投票成功！"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"投票失败：{str(e)}")
    finally:
        cursor.close()
        conn.close()


@app.get("/api/blockchain/test")
def test_blockchain():
    return {
        "blockchain_connected": w3.is_connected(),
        "current_block": w3.eth.block_number,
    }


@app.get("/api/contract/info")
def contract_info():
    """返回前端需要的合约信息"""
    return {
        "address": CONTRACT_ADDRESS,
        "chain_id": CHAIN_ID,
        "abi": CONTRACT_ABI,
        "rpc_url": RPC_URL,
    }
