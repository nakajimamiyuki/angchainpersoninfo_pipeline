# db_utils.py
# 导入必要的模块
import pymysql  # 用于连接 MySQL 数据库
import json  # 用于处理 JSON 数据
from config import MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DB  # 从配置文件导入数据库连接参数

# 定义获取数据库连接的函数
def get_connection():
    # 返回一个 pymysql 连接对象，使用配置中的参数
    return pymysql.connect(
        host=MYSQL_HOST,  # 数据库主机地址
        port=MYSQL_PORT,  # 数据库端口
        user=MYSQL_USER,  # 数据库用户名
        password=MYSQL_PASSWORD,  # 数据库密码
        database=MYSQL_DB,  # 数据库名称
        charset='utf8mb4',  # 字符集，支持 UTF-8
        autocommit=True  # 自动提交事务
    )

# 定义创建表的函数，如果表不存在则创建
def create_table_if_not_exists(table_name):
    # 获取数据库连接
    conn = get_connection()
    # 创建游标对象
    cursor = conn.cursor()
    # 执行 SQL 语句创建表
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS `{table_name}` (
            id INT AUTO_INCREMENT PRIMARY KEY,  # 自增主键
            data JSON  # JSON 类型的数据列
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;  # 使用 InnoDB 引擎和 UTF-8 字符集
    """)
    # 关闭游标
    cursor.close()
    # 关闭连接
    conn.close()

# 定义保存 JSON 数据的函数
def save_json_data(table_name, data):
    # 获取数据库连接
    conn = get_connection()
    # 创建游标对象
    cursor = conn.cursor()
    # 执行插入语句，将数据作为 JSON 插入
    cursor.execute(f"INSERT INTO `{table_name}` (data) VALUES (%s)", (json.dumps(data, ensure_ascii=False),))
    # 关闭游标
    cursor.close()
    # 关闭连接
    conn.close()

# 定义加载最新数据的函数
def load_latest_data(table_name):
    # 获取数据库连接
    conn = get_connection()
    # 创建游标对象
    cursor = conn.cursor()
    # 执行查询语句，获取最新的数据
    cursor.execute(f"SELECT data FROM `{table_name}` ORDER BY id DESC LIMIT 1")
    # 获取一行数据
    row = cursor.fetchone()
    # 关闭游标
    cursor.close()
    # 关闭连接
    conn.close()
    # 如果有数据，返回解析后的 JSON，否则返回 None
    return json.loads(row[0]) if row else None