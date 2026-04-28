"""参数化测试执行器，负责把 Excel 用例串联成请求、断言与提取的完整流程。"""

import logging

import pytest
from jinja2 import Template

from utils.allure_utils import allure_init
from utils.analyse_case import analyse_case
from utils.asserts import http_assert, jdbc_assert
from utils.excel_utils import read_excel
from utils.extractor import perform_extractions
from utils.send_request import send_http_request


class TestRunner:
    """承载所有 Excel 接口用例的统一执行入口。"""

    # 预先读取全部 Excel 用例，供参数化测试直接使用。
    data = read_excel()

    # 保存前置提取出来的全局变量，供后续用例模板渲染使用。
    all = {}

    @pytest.mark.parametrize("case", data)
    def test_case(self, case):
        """执行单条测试用例：渲染变量、发请求、断言响应并提取后续依赖数据。"""
        # 获取类级别保存的全局变量容器。
        all = self.all

        # 用已提取变量渲染当前用例内容，支持 Excel 中写模板占位符。
        case = eval(Template(str(case)).render(all))

        # 初始化当前用例在 Allure 报告中的标题、模块和场景信息。
        allure_init(case)

        # 记录当前执行的用例描述信息，便于排查问题。
        logging.info(f"0.用例ID:{case['id']} 模块:{case['feature']} 场景:{case['story']} 标题:{case['title']}")

        # 第一步：把 Excel 行数据解析成标准请求参数。
        request_data = analyse_case(case)

        # 第二步：发送 HTTP 请求并拿到响应结果。
        res = send_http_request(**request_data)

        # 第三步：执行 HTTP 断言。
        http_assert(case, res)

        # 第四步：执行数据库断言。
        jdbc_assert(case)

        # 第五步：从响应或数据库里提取后续用例依赖的数据。
        perform_extractions(case, all, res)
