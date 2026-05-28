from fastapi import FastAPI, HTTPException
# 🔥 修复：正确的跨域中间件导入路径
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pymysql
from web3 import Web3

# 1. 数据库配置（匹配你的 voting 库 + 表结构）
DB_HOST = "localhost"
DB_PORT = 3306
DB_USER = "root"           # 你的MySQL用户名
DB_PASSWORD = "123456"     # 你的MySQL密码
DB_NAME = "voting"        # 你的数据库名

# 2. 区块链连接（Ganache默认地址）
RPC_URL = "http://127.0.0.1:7545"
w3 = Web3(Web3.HTTPProvider(RPC_URL))

# 初始化FastAPI
app = FastAPI()

# 🔥 修复：正确的跨域配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------
# 数据库连接工具函数
# --------------------------
def get_db_connection():
    try:
        conn = pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        return conn
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"数据库连接失败：{str(e)}")

# --------------------------
# 请求参数模型
# --------------------------
class VotingTopicCreate(BaseModel):
    title: str          # 投票标题
    description: str    # 投票描述
    option_names: list[str] # 投票选项（至少2个）

class VoteRequest(BaseModel):
    topic_id: int       # 投票主题ID
    option_id: int      # 投票选项ID
    wallet_address: str # 投票人钱包地址

# --------------------------
# 接口1：创建投票主题 + 选项
# --------------------------
@app.post("/api/topic/create")
def create_topic(data: VotingTopicCreate):
    if len(data.option_names) < 2:
        raise HTTPException(status_code=400, detail="至少需要2个投票选项")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 插入投票主题表
        cursor.execute(
            "INSERT INTO vote_topic (title, description) VALUES (%s, %s)",
            (data.title, data.description)
        )
        topic_id = cursor.lastrowid

        # 插入投票选项表
        for name in data.option_names:
            cursor.execute(
                "INSERT INTO vote_option (topic_id, option_name) VALUES (%s, %s)",
                (topic_id, name)
            )
        
        conn.commit()
        return {
            "success": True,
            "topic_id": topic_id,
            "message": "投票主题创建成功"
        }
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"创建失败：{str(e)}")
    finally:
        cursor.close()
        conn.close()

# --------------------------
# 接口2：获取所有投票主题
# --------------------------
@app.get("/api/topic/list")
def get_all_topics():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM vote_topic ORDER BY create_time DESC")
        topics = cursor.fetchall()
        return topics
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败：{str(e)}")
    finally:
        cursor.close()
        conn.close()

# --------------------------
# 接口3：获取单个主题的所有选项
# --------------------------
@app.get("/api/option/list/{topic_id}")
def get_topic_options(topic_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT * FROM vote_option WHERE topic_id = %s",
            (topic_id,)
        )
        options = cursor.fetchall()
        return options
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败：{str(e)}")
    finally:
        cursor.close()
        conn.close()

# --------------------------
# 接口4：投票（票数+1）
# --------------------------
@app.post("/api/vote")
def vote(req: VoteRequest):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE vote_option SET vote_count = vote_count + 1 WHERE id = %s AND topic_id = %s",
            (req.option_id, req.topic_id)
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

# --------------------------
# 接口5：区块链连接测试
# --------------------------
@app.get("/api/blockchain/test")
def test_blockchain():
    return {
        "blockchain_connected": w3.is_connected(),
        "current_block": w3.eth.block_number
    }