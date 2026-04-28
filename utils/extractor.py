"""提取器模块，统一处理 JSON、数据库和正则三类后置数据提取逻辑。"""

import logging

import allure

from utils.get_keywords import GetKeywords
from utils.regex import *
from utils.send_request import send_jdbc_request


class Extractor(object):
    """提取器基类，定义公共数据和通用工具方法。"""

    def __init__(self, case, all_vars):
        """初始化当前用例和全局变量容器。"""
        self.case = case
        self.all_vars = all_vars

    def extract(self, res=None):
        """提取动作由子类实现。"""
        raise NotImplementedError("所有的子类必须实现extract方法")

    def log_extraction(self, extraction_type, data):
        """统一记录提取日志。"""
        logging.info(f"4.{extraction_type}, 根据{data}提取数据, 此时全局变量为: {self.all_vars}")

    def add_to_all_vars(self, key, value):
        """把提取结果写入全局变量池。"""
        if key in self.all_vars:
            logging.warning(f"提取器：全局变量内的{key}已经存在，目前是替换值")
        self.all_vars[key] = value

    def eval_data(self, data_str):
        """把 Excel 中的字符串配置解析成 Python 对象。"""
        try:
            return eval(data_str) if data_str else None
        except Exception as e:
            logging.error(f"提取器使用eval的时候抛出异常，数据是：{data_str}，异常是：{e}。请检查excel里面是否按照字典的格式写的")


class JsonExtractor(Extractor):
    """JSON 响应提取器。"""

    @allure.step("4.JSON提取")
    def extract(self, res):
        """从 HTTP 响应结果中提取指定 JSON 字段。"""
        if self.case["jsonExData"]:
            # 遍历配置中的目标变量名和 jsonpath 关键字。
            for key, value in self.eval_data(self.case["jsonExData"]).items():
                value = GetKeywords.get_keyword(res, value)
                self.add_to_all_vars(key, value)
            self.log_extraction("JSON提取", self.case["jsonExData"])


class JDBCExtractor(Extractor):
    """数据库提取器。"""

    @allure.step("4.JDBC提取")
    def extract(self):
        """执行 SQL 并提取数据库查询结果。"""
        if self.case["sqlExData"]:
            for key, value in self.eval_data(self.case["sqlExData"]).items():
                value = send_jdbc_request(value)
                self.add_to_all_vars(key, value)
            self.log_extraction("JDBC提取", self.case["sqlExData"])


class ReExtractor(Extractor):
    """正则表达式提取器。"""

    @allure.step("4.正则提取")
    def extract(self, res):
        """对响应文本执行正则提取。"""
        if self.case["reExData"]:
            for key, value in self.eval_data(self.case["reExData"]).items():
                # 正则表达式提取后，把结果写入全局变量。
                v = re_match_value(str(res), value)
                self.add_to_all_vars(key, v)

            self.log_extraction("正则提取", self.case["reExData"])


def perform_extractions(case, all_vars, response):
    """执行全部提取器的统一入口。"""
    # 构造当前支持的全部提取器实例。
    extractions = [
        JsonExtractor(case, all_vars),
        JDBCExtractor(case, all_vars),
        ReExtractor(case, all_vars)
    ]

    # 逐个执行提取器，互不影响。
    for extractor in extractions:
        try:
            # JSON 提取和正则提取依赖 HTTP 响应结果。
            if isinstance(extractor, JsonExtractor) or isinstance(extractor, ReExtractor):
                extractor.extract(response)
            elif isinstance(extractor, JDBCExtractor):
                # 数据库提取只依赖 SQL 配置。
                extractor.extract()
        except Exception as e:
            logging.error(f"在执行{type(extractor).__name__}发生错误：{e}")
