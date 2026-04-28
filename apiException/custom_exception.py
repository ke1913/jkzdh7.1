"""数据库访问相关异常定义，统一封装连接、查询和执行 SQL 失败场景。"""


class DatabaseException(Exception):
    """数据库连接异常。"""

    def __init__(self, message="数据库连接异常，请检查数据库是否启动"):
        # 调用父类初始化方法，把错误信息传给标准异常体系。
        super().__init__(message, -1)


class GetDataException(Exception):
    """数据库查询异常。"""

    def __init__(self, message="数据库查询异常，请检查查询语句的表，字段是否存在"):
        # 调用父类初始化方法，保持统一的错误结构。
        super().__init__(message, -1)


class ExecuteSqlException(Exception):
    """数据库执行 SQL 异常。"""

    def __init__(self, message="数据库修改，删除异常，请检查sql语句的表"):
        # 调用父类初始化方法，保持统一的错误结构。
        super().__init__(message, -1)
