"""数据库访问封装，提供单例连接、查询、执行 SQL 和上下文管理能力。"""

import logging

import pymysql
from pymysql.cursors import DictCursor

from apiException.custom_exception import *
from utils.config_parser import GetConfig
from utils.decorator import singleton


@singleton
class Database:
    """数据库操作类，使用单例模式复用连接。"""

    def __init__(self):
        # 初始化时立即建立连接，供后续查询与执行复用。
        self.__db = self.__get_connection()

    @staticmethod
    def __get_connection():
        """创建并返回数据库连接对象。"""
        # 从配置文件中读取连接参数。
        __data = GetConfig().get_database_data()
        print(__data)
        try:
            conn = pymysql.Connect(
                # 通过字典解包传入 host、port、user、password 等字段。
                **__data,
                autocommit=True
            )
            return conn
        except Exception as e:
            # 记录底层异常详情，并抛出统一的业务异常。
            logging.error(f"数据库连接失败，错误信息: {e}")
            raise DatabaseException()

    def get_one(self, sql):
        """执行查询 SQL，并返回第一条结果。"""
        try:
            if self.__db:
                # 使用 DictCursor 让查询结果以字典形式返回。
                with self.__db.cursor(DictCursor) as cur:
                    cur.execute(sql)
                    return cur.fetchone()
        except Exception as e:
            logging.error(f"数据库查询失败，错误信息: {e}")
            raise GetDataException()

    def execute_sql(self, *sqls):
        """执行一条或多条增删改 SQL。"""
        try:
            if self.__db:
                with self.__db.cursor(DictCursor) as cur:
                    # 依次执行传入的每一条 SQL。
                    for sql in sqls:
                        cur.execute(sql)
        except Exception as e:
            logging.error(f"数据库修改或删除失败，错误信息: {e}")
            raise ExecuteSqlException()

    def close(self):
        """关闭数据库连接。"""
        self.__db.close()

    def __enter__(self):
        """进入 with 上下文时返回自身实例。"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """退出 with 上下文时自动关闭数据库连接。"""
        self.close()


if __name__ == "__main__":
    # 这里保留原始调试代码，便于手工验证单例和查询逻辑。
    db = Database()
    print(db)
    db2 = Database()
    print(db2)
    SQL2 = 'select * from base_data_customer'
    print(db.get_one(SQL2))
