"""请求发送适配层，对外暴露 HTTP 请求和数据库查询的统一调用入口。"""

from utils.database import Database
from utils.decorator import http_request_wrapper


@http_request_wrapper
def send_http_request(**request_data):
    """返回 HTTP 请求参数，由装饰器负责真正发送请求。"""
    return request_data


def send_jdbc_request(sql):
    """执行 SQL 并返回单条查询结果。"""
    return Database().get_one(sql)
